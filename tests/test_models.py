"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError

from k8s_template_engine.models import (
    ContainerPort,
    EnvVar,
    HAConfig,
    HorizontalPodAutoscaler,
    MicroserviceConfig,
    MicroserviceSpec,
    Resources,
    ResourceRequirements,
    Service,
    ServicePort,
    ServiceType,
)


def test_resource_requirements():
    """Test ResourceRequirements model."""
    resources = ResourceRequirements(cpu="100m", memory="128Mi")
    assert resources.cpu == "100m"
    assert resources.memory == "128Mi"

    # Test defaults
    resources = ResourceRequirements()
    assert resources.cpu == "100m"
    assert resources.memory == "128Mi"


def test_resources():
    """Test Resources model."""
    resources = Resources(
        requests=ResourceRequirements(cpu="100m", memory="128Mi"),
        limits=ResourceRequirements(cpu="500m", memory="512Mi"),
    )
    assert resources.requests.cpu == "100m"
    assert resources.limits.memory == "512Mi"


def test_container_port():
    """Test ContainerPort model."""
    port = ContainerPort(name="http", container_port=8080)
    assert port.name == "http"
    assert port.container_port == 8080
    assert port.protocol == "TCP"


def test_env_var():
    """Test EnvVar model."""
    # Direct value
    env = EnvVar(name="LOG_LEVEL", value="info")
    assert env.name == "LOG_LEVEL"
    assert env.value == "info"

    # Value from source
    env = EnvVar(
        name="DB_PASSWORD",
        value_from={"secretKeyRef": {"name": "db-secret", "key": "password"}},
    )
    assert env.name == "DB_PASSWORD"
    assert env.value_from["secretKeyRef"]["name"] == "db-secret"


def test_service():
    """Test Service model."""
    service = Service(
        enabled=True,
        type=ServiceType.CLUSTER_IP,
        ports=[ServicePort(name="http", port=80, target_port=8080)],
    )
    assert service.enabled is True
    assert service.type == ServiceType.CLUSTER_IP
    assert len(service.ports) == 1
    assert service.ports[0].name == "http"


def test_ha_config():
    """Test HAConfig model."""
    ha = HAConfig(replicas=5)
    assert ha.replicas == 5
    assert ha.pod_disruption_budget.enabled is True
    assert ha.anti_affinity is True

    # Test minimum replicas
    ha = HAConfig(replicas=1)
    assert ha.replicas == 1


def test_hpa_config():
    """Test HorizontalPodAutoscaler model."""
    hpa = HorizontalPodAutoscaler(
        enabled=True, min_replicas=2, max_replicas=10, target_cpu_utilization=70
    )
    assert hpa.enabled is True
    assert hpa.min_replicas == 2
    assert hpa.max_replicas == 10
    assert hpa.target_cpu_utilization == 70


def test_microservice_spec_minimal():
    """Test minimal MicroserviceSpec."""
    spec = MicroserviceSpec(
        name="test-api",
        namespace="default",
        image="test:1.0.0",
        ports=[ContainerPort(name="http", container_port=8080)],
        service=Service(
            enabled=True,
            ports=[ServicePort(name="http", port=80, target_port=8080)],
        ),
    )
    assert spec.name == "test-api"
    assert spec.image == "test:1.0.0"
    assert len(spec.ports) == 1


def test_microservice_config_minimal():
    """Test minimal MicroserviceConfig."""
    config = MicroserviceConfig(
        spec=MicroserviceSpec(
            name="test-api",
            namespace="default",
            image="test:1.0.0",
            ports=[ContainerPort(name="http", container_port=8080)],
            service=Service(
                enabled=True,
                ports=[ServicePort(name="http", port=80, target_port=8080)],
            ),
        )
    )
    assert config.spec.name == "test-api"
    assert config.ha.replicas == 3  # default
    assert config.scalability.horizontal_pod_autoscaler.enabled is True


def test_environment_validation():
    """Test environment name uniqueness validation."""
    from k8s_template_engine.models import EnvironmentConfig, EnvironmentOverride

    config = MicroserviceConfig(
        spec=MicroserviceSpec(
            name="test-api",
            namespace="default",
            image="test:1.0.0",
            ports=[ContainerPort(name="http", container_port=8080)],
            service=Service(
                enabled=True,
                ports=[ServicePort(name="http", port=80, target_port=8080)],
            ),
        ),
        environments=[
            EnvironmentConfig(name="dev", overrides=EnvironmentOverride()),
            EnvironmentConfig(name="prod", overrides=EnvironmentOverride()),
        ],
    )
    assert len(config.environments) == 2

    # Test duplicate environment names
    with pytest.raises(ValidationError):
        MicroserviceConfig(
            spec=MicroserviceSpec(
                name="test-api",
                namespace="default",
                image="test:1.0.0",
                ports=[ContainerPort(name="http", container_port=8080)],
                service=Service(
                    enabled=True,
                    ports=[ServicePort(name="http", port=80, target_port=8080)],
                ),
            ),
            environments=[
                EnvironmentConfig(name="dev", overrides=EnvironmentOverride()),
                EnvironmentConfig(name="dev", overrides=EnvironmentOverride()),
            ],
        )


def test_get_environment_config():
    """Test getting environment configuration."""
    from k8s_template_engine.models import EnvironmentConfig, EnvironmentOverride

    config = MicroserviceConfig(
        spec=MicroserviceSpec(
            name="test-api",
            namespace="default",
            image="test:1.0.0",
            ports=[ContainerPort(name="http", container_port=8080)],
            service=Service(
                enabled=True,
                ports=[ServicePort(name="http", port=80, target_port=8080)],
            ),
        ),
        environments=[
            EnvironmentConfig(name="dev", overrides=EnvironmentOverride(replicas=1)),
            EnvironmentConfig(name="prod", overrides=EnvironmentOverride(replicas=5)),
        ],
    )

    dev_env = config.get_environment_config("dev")
    assert dev_env is not None
    assert dev_env.name == "dev"
    assert dev_env.overrides.replicas == 1

    # Test non-existent environment
    assert config.get_environment_config("staging") is None
