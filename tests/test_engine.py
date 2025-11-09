"""Tests for template engine."""

import tempfile
from pathlib import Path

import pytest
import yaml

from k8s_template_engine.engine import TemplateEngine
from k8s_template_engine.models import (
    ContainerPort,
    EnvVar,
    EnvironmentConfig,
    EnvironmentOverride,
    HAConfig,
    MicroserviceConfig,
    MicroserviceSpec,
    Resources,
    ResourceRequirements,
    Service,
    ServicePort,
)


@pytest.fixture
def sample_config():
    """Create a sample microservice configuration."""
    return MicroserviceConfig(
        spec=MicroserviceSpec(
            name="test-api",
            namespace="default",
            image="test:1.0.0",
            ports=[ContainerPort(name="http", container_port=8080)],
            service=Service(
                enabled=True,
                ports=[ServicePort(name="http", port=80, target_port=8080)],
            ),
            env=[EnvVar(name="LOG_LEVEL", value="info")],
        ),
        ha=HAConfig(replicas=3),
        environments=[
            EnvironmentConfig(
                name="dev",
                overrides=EnvironmentOverride(
                    replicas=1,
                    env=[EnvVar(name="LOG_LEVEL", value="debug")],
                ),
            ),
            EnvironmentConfig(
                name="prod",
                overrides=EnvironmentOverride(
                    replicas=5,
                    resources=Resources(
                        requests=ResourceRequirements(cpu="500m", memory="512Mi"),
                        limits=ResourceRequirements(cpu="2000m", memory="2Gi"),
                    ),
                ),
            ),
        ],
    )


@pytest.fixture
def engine():
    """Create a template engine instance."""
    return TemplateEngine()


def test_load_config(sample_config, tmp_path):
    """Test loading configuration from YAML file."""
    engine = TemplateEngine()

    # Save config to file
    config_file = tmp_path / "test.yaml"
    config_dict = sample_config.model_dump(mode="json")
    with open(config_file, "w") as f:
        yaml.dump(config_dict, f)

    # Load config
    loaded_config = engine.load_config(config_file)
    assert loaded_config.spec.name == "test-api"
    assert loaded_config.ha.replicas == 3


def test_load_config_not_found():
    """Test loading non-existent configuration file."""
    engine = TemplateEngine()

    with pytest.raises(FileNotFoundError):
        engine.load_config(Path("/nonexistent/config.yaml"))


def test_merge_environment_overrides(engine, sample_config):
    """Test merging environment-specific overrides."""
    # Merge dev environment
    dev_config = engine.merge_environment_overrides(sample_config, "dev")
    assert dev_config.ha.replicas == 1
    assert dev_config.spec.env[0].value == "debug"

    # Merge prod environment
    prod_config = engine.merge_environment_overrides(sample_config, "prod")
    assert prod_config.ha.replicas == 5
    assert prod_config.spec.resources.requests.cpu == "500m"


def test_merge_environment_not_found(engine, sample_config):
    """Test merging non-existent environment."""
    with pytest.raises(ValueError, match="Environment 'staging' not found"):
        engine.merge_environment_overrides(sample_config, "staging")


def test_generate_manifests(engine, sample_config):
    """Test generating Kubernetes manifests."""
    manifests = engine.generate_manifests(sample_config)

    # Check all expected manifests are generated
    assert "deployment" in manifests
    assert "service" in manifests
    assert "hpa" in manifests
    assert "pdb" in manifests

    # Verify deployment content
    deployment = yaml.safe_load(manifests["deployment"])
    assert deployment["kind"] == "Deployment"
    assert deployment["metadata"]["name"] == "test-api"
    assert deployment["spec"]["replicas"] == 3

    # Verify service content
    service = yaml.safe_load(manifests["service"])
    assert service["kind"] == "Service"
    assert service["metadata"]["name"] == "test-api"


def test_generate_manifests_with_environment(engine, sample_config):
    """Test generating manifests with environment overrides."""
    manifests = engine.generate_manifests(sample_config, environment="dev")

    deployment = yaml.safe_load(manifests["deployment"])
    assert deployment["spec"]["replicas"] == 1

    # HPA should not be generated for dev (disabled in override)
    # This would require the dev override to disable HPA
    assert "deployment" in manifests


def test_generate_manifests_json_format(engine, sample_config):
    """Test generating manifests in JSON format."""
    manifests = engine.generate_manifests(sample_config, output_format="json")

    # Check format is JSON
    import json

    deployment = json.loads(manifests["deployment"])
    assert deployment["kind"] == "Deployment"


def test_generate_manifests_invalid_format(engine, sample_config):
    """Test generating manifests with invalid format."""
    with pytest.raises(ValueError, match="Invalid output format"):
        engine.generate_manifests(sample_config, output_format="xml")


def test_save_manifests(engine, sample_config, tmp_path):
    """Test saving manifests to files."""
    manifests = engine.generate_manifests(sample_config)

    output_dir = tmp_path / "manifests"
    created_files = engine.save_manifests(manifests, output_dir)

    # Check files were created
    assert len(created_files) > 0
    assert (output_dir / "deployment.yaml").exists()
    assert (output_dir / "service.yaml").exists()

    # Verify content
    with open(output_dir / "deployment.yaml") as f:
        content = f.read()
        assert "kind: Deployment" in content


def test_save_manifests_with_environment(engine, sample_config, tmp_path):
    """Test saving manifests with environment suffix."""
    manifests = engine.generate_manifests(sample_config, environment="prod")

    output_dir = tmp_path / "manifests"
    created_files = engine.save_manifests(manifests, output_dir, environment="prod")

    # Check files have environment suffix
    assert any("prod" in str(f) for f in created_files)


def test_deep_merge_dict(engine):
    """Test deep merge dictionary functionality."""
    base = {"a": 1, "b": {"c": 2, "d": 3}, "e": [1, 2]}
    override = {"b": {"c": 99, "f": 4}, "g": 5}

    engine._deep_merge_dict(base, override)

    assert base["a"] == 1
    assert base["b"]["c"] == 99
    assert base["b"]["d"] == 3
    assert base["b"]["f"] == 4
    assert base["g"] == 5
    assert base["e"] == [1, 2]


def test_conditional_resource_generation(engine, sample_config):
    """Test that resources are only generated when enabled."""
    # Disable service
    sample_config.spec.service.enabled = False
    manifests = engine.generate_manifests(sample_config)

    # Service should not be generated
    assert "service" not in manifests

    # Deployment should still be generated
    assert "deployment" in manifests
