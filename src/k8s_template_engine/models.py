"""Pydantic models for Kubernetes microservice configuration."""

from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, field_validator


class ResourceRequirements(BaseModel):
    """Resource requirements for CPU and memory."""

    cpu: str = Field(default="100m", description="CPU request/limit (e.g., '100m', '1')")
    memory: str = Field(default="128Mi", description="Memory request/limit (e.g., '128Mi', '1Gi')")


class Resources(BaseModel):
    """Container resource requests and limits."""

    requests: ResourceRequirements = Field(
        default_factory=lambda: ResourceRequirements(cpu="100m", memory="128Mi")
    )
    limits: ResourceRequirements = Field(
        default_factory=lambda: ResourceRequirements(cpu="500m", memory="512Mi")
    )


class LivenessProbe(BaseModel):
    """Liveness probe configuration."""

    enabled: bool = Field(default=True, description="Enable liveness probe")
    path: str = Field(default="/health", description="Health check endpoint path")
    port: int = Field(default=8080, description="Health check port")
    initial_delay_seconds: int = Field(default=30, description="Initial delay before probing")
    period_seconds: int = Field(default=10, description="Probe frequency")
    timeout_seconds: int = Field(default=5, description="Probe timeout")
    failure_threshold: int = Field(default=3, description="Failures before restart")


class ReadinessProbe(BaseModel):
    """Readiness probe configuration."""

    enabled: bool = Field(default=True, description="Enable readiness probe")
    path: str = Field(default="/ready", description="Readiness check endpoint path")
    port: int = Field(default=8080, description="Readiness check port")
    initial_delay_seconds: int = Field(default=10, description="Initial delay before probing")
    period_seconds: int = Field(default=5, description="Probe frequency")
    timeout_seconds: int = Field(default=3, description="Probe timeout")
    failure_threshold: int = Field(default=3, description="Failures before marking unready")


class StartupProbe(BaseModel):
    """Startup probe configuration for slow-starting containers."""

    enabled: bool = Field(default=False, description="Enable startup probe")
    path: str = Field(default="/health", description="Startup check endpoint path")
    port: int = Field(default=8080, description="Startup check port")
    initial_delay_seconds: int = Field(default=0, description="Initial delay before probing")
    period_seconds: int = Field(default=10, description="Probe frequency")
    timeout_seconds: int = Field(default=5, description="Probe timeout")
    failure_threshold: int = Field(default=30, description="Failures before restart")


class ContainerPort(BaseModel):
    """Container port configuration."""

    name: str = Field(description="Port name")
    container_port: int = Field(description="Container port number")
    protocol: str = Field(default="TCP", description="Protocol (TCP/UDP)")


class EnvVar(BaseModel):
    """Environment variable configuration."""

    name: str = Field(description="Environment variable name")
    value: Optional[str] = Field(default=None, description="Direct value")
    value_from: Optional[Dict[str, Any]] = Field(
        default=None, description="Source for value (configMap, secret, etc.)"
    )


class VolumeMount(BaseModel):
    """Volume mount configuration."""

    name: str = Field(description="Volume name")
    mount_path: str = Field(description="Mount path in container")
    sub_path: Optional[str] = Field(default=None, description="Sub-path within volume")
    read_only: bool = Field(default=False, description="Read-only mount")


class Volume(BaseModel):
    """Volume configuration."""

    name: str = Field(description="Volume name")
    type: str = Field(description="Volume type (configMap, secret, emptyDir, persistentVolumeClaim)")
    source: Dict[str, Any] = Field(description="Volume source configuration")


class PodDisruptionBudget(BaseModel):
    """Pod Disruption Budget configuration for HA."""

    enabled: bool = Field(default=True, description="Enable PDB")
    min_available: Optional[Union[int, str]] = Field(
        default=1, description="Minimum available pods (number or percentage)"
    )
    max_unavailable: Optional[Union[int, str]] = Field(
        default=None, description="Maximum unavailable pods (number or percentage)"
    )


class HAConfig(BaseModel):
    """High Availability configuration."""

    replicas: int = Field(default=3, ge=1, description="Number of pod replicas")
    pod_disruption_budget: PodDisruptionBudget = Field(
        default_factory=PodDisruptionBudget,
        description="Pod Disruption Budget configuration",
    )
    anti_affinity: bool = Field(
        default=True, description="Enable pod anti-affinity to spread across nodes"
    )
    topology_spread: bool = Field(
        default=True, description="Enable topology spread constraints"
    )
    topology_spread_max_skew: int = Field(
        default=1, description="Maximum difference in pod distribution"
    )


class HPAMetric(BaseModel):
    """Horizontal Pod Autoscaler metric configuration."""

    type: str = Field(description="Metric type (Resource, Pods, Object, External)")
    name: str = Field(description="Metric name")
    target_type: str = Field(
        default="Utilization", description="Target type (Utilization, Value, AverageValue)"
    )
    target_value: Union[int, str] = Field(description="Target value for scaling")


class HorizontalPodAutoscaler(BaseModel):
    """Horizontal Pod Autoscaler configuration."""

    enabled: bool = Field(default=True, description="Enable HPA")
    min_replicas: int = Field(default=2, ge=1, description="Minimum number of replicas")
    max_replicas: int = Field(default=10, ge=1, description="Maximum number of replicas")
    target_cpu_utilization: Optional[int] = Field(
        default=70, ge=1, le=100, description="Target CPU utilization percentage"
    )
    target_memory_utilization: Optional[int] = Field(
        default=None, ge=1, le=100, description="Target memory utilization percentage"
    )
    custom_metrics: List[HPAMetric] = Field(
        default_factory=list, description="Custom metrics for scaling"
    )
    scale_down_stabilization_seconds: int = Field(
        default=300, description="Stabilization window for scale down"
    )


class VerticalPodAutoscaler(BaseModel):
    """Vertical Pod Autoscaler configuration."""

    enabled: bool = Field(default=False, description="Enable VPA")
    update_mode: str = Field(
        default="Auto", description="Update mode (Off, Initial, Recreate, Auto)"
    )
    min_allowed: Optional[ResourceRequirements] = Field(
        default=None, description="Minimum allowed resources"
    )
    max_allowed: Optional[ResourceRequirements] = Field(
        default=None, description="Maximum allowed resources"
    )


class ScalabilityConfig(BaseModel):
    """Scalability configuration including HPA and VPA."""

    horizontal_pod_autoscaler: HorizontalPodAutoscaler = Field(
        default_factory=HorizontalPodAutoscaler,
        description="Horizontal Pod Autoscaler configuration",
    )
    vertical_pod_autoscaler: VerticalPodAutoscaler = Field(
        default_factory=VerticalPodAutoscaler,
        description="Vertical Pod Autoscaler configuration",
    )


class ServiceType(str, Enum):
    """Kubernetes Service types."""

    CLUSTER_IP = "ClusterIP"
    NODE_PORT = "NodePort"
    LOAD_BALANCER = "LoadBalancer"
    EXTERNAL_NAME = "ExternalName"


class ServicePort(BaseModel):
    """Service port configuration."""

    name: str = Field(description="Port name")
    port: int = Field(description="Service port")
    target_port: Union[int, str] = Field(description="Target port on pod")
    protocol: str = Field(default="TCP", description="Protocol (TCP/UDP)")
    node_port: Optional[int] = Field(default=None, description="Node port (for NodePort type)")


class Service(BaseModel):
    """Kubernetes Service configuration."""

    enabled: bool = Field(default=True, description="Enable service")
    type: ServiceType = Field(default=ServiceType.CLUSTER_IP, description="Service type")
    ports: List[ServicePort] = Field(description="Service ports")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Service annotations")
    session_affinity: Optional[str] = Field(default=None, description="Session affinity")


class IngressTLS(BaseModel):
    """Ingress TLS configuration."""

    enabled: bool = Field(default=False, description="Enable TLS")
    secret_name: Optional[str] = Field(default=None, description="TLS secret name")
    hosts: List[str] = Field(default_factory=list, description="TLS hosts")


class IngressPath(BaseModel):
    """Ingress path configuration."""

    path: str = Field(description="URL path")
    path_type: str = Field(default="Prefix", description="Path type (Prefix, Exact, ImplementationSpecific)")
    service_name: Optional[str] = Field(default=None, description="Backend service name")
    service_port: Union[int, str] = Field(description="Backend service port")


class IngressRule(BaseModel):
    """Ingress rule configuration."""

    host: str = Field(description="Hostname")
    paths: List[IngressPath] = Field(description="Paths for this host")


class Ingress(BaseModel):
    """Kubernetes Ingress configuration."""

    enabled: bool = Field(default=False, description="Enable ingress")
    class_name: Optional[str] = Field(default="nginx", description="Ingress class name")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Ingress annotations")
    rules: List[IngressRule] = Field(default_factory=list, description="Ingress rules")
    tls: IngressTLS = Field(default_factory=IngressTLS, description="TLS configuration")


class NetworkPolicy(BaseModel):
    """Network Policy configuration."""

    enabled: bool = Field(default=False, description="Enable network policy")
    ingress_rules: List[Dict[str, Any]] = Field(
        default_factory=list, description="Ingress rules"
    )
    egress_rules: List[Dict[str, Any]] = Field(
        default_factory=list, description="Egress rules"
    )


class ServiceMesh(BaseModel):
    """Service Mesh configuration (e.g., Istio)."""

    enabled: bool = Field(default=False, description="Enable service mesh")
    inject_sidecar: bool = Field(default=True, description="Inject sidecar proxy")
    virtual_service: bool = Field(default=False, description="Create VirtualService")
    destination_rule: bool = Field(default=False, description="Create DestinationRule")
    traffic_policy: Optional[Dict[str, Any]] = Field(
        default=None, description="Traffic policy configuration"
    )


class SecurityContext(BaseModel):
    """Security context configuration."""

    run_as_non_root: bool = Field(default=True, description="Run as non-root user")
    run_as_user: Optional[int] = Field(default=1000, description="User ID to run as")
    run_as_group: Optional[int] = Field(default=1000, description="Group ID to run as")
    fs_group: Optional[int] = Field(default=1000, description="Filesystem group ID")
    read_only_root_filesystem: bool = Field(
        default=True, description="Read-only root filesystem"
    )
    allow_privilege_escalation: bool = Field(
        default=False, description="Allow privilege escalation"
    )
    capabilities_drop: List[str] = Field(
        default_factory=lambda: ["ALL"], description="Capabilities to drop"
    )
    capabilities_add: List[str] = Field(
        default_factory=list, description="Capabilities to add"
    )


class Monitoring(BaseModel):
    """Monitoring configuration."""

    enabled: bool = Field(default=True, description="Enable monitoring")
    prometheus_scrape: bool = Field(default=True, description="Enable Prometheus scraping")
    metrics_path: str = Field(default="/metrics", description="Metrics endpoint path")
    metrics_port: int = Field(default=8080, description="Metrics port")
    service_monitor: bool = Field(default=False, description="Create ServiceMonitor CRD")


class ConfigMapRef(BaseModel):
    """ConfigMap reference."""

    name: str = Field(description="ConfigMap name")
    optional: bool = Field(default=False, description="Optional ConfigMap")


class SecretRef(BaseModel):
    """Secret reference."""

    name: str = Field(description="Secret name")
    optional: bool = Field(default=False, description="Optional Secret")


class MicroserviceSpec(BaseModel):
    """Core microservice specification."""

    name: str = Field(description="Microservice name")
    namespace: str = Field(default="default", description="Kubernetes namespace")
    image: str = Field(description="Container image")
    image_pull_policy: str = Field(default="IfNotPresent", description="Image pull policy")
    image_pull_secrets: List[str] = Field(
        default_factory=list, description="Image pull secrets"
    )

    # Container configuration
    command: Optional[List[str]] = Field(default=None, description="Container command")
    args: Optional[List[str]] = Field(default=None, description="Container arguments")
    ports: List[ContainerPort] = Field(description="Container ports")
    env: List[EnvVar] = Field(default_factory=list, description="Environment variables")
    env_from_config_maps: List[ConfigMapRef] = Field(
        default_factory=list, description="ConfigMaps to load as env vars"
    )
    env_from_secrets: List[SecretRef] = Field(
        default_factory=list, description="Secrets to load as env vars"
    )

    # Resources and probes
    resources: Resources = Field(default_factory=Resources, description="Resource requirements")
    liveness_probe: LivenessProbe = Field(
        default_factory=LivenessProbe, description="Liveness probe"
    )
    readiness_probe: ReadinessProbe = Field(
        default_factory=ReadinessProbe, description="Readiness probe"
    )
    startup_probe: StartupProbe = Field(
        default_factory=StartupProbe, description="Startup probe"
    )

    # Volumes
    volume_mounts: List[VolumeMount] = Field(
        default_factory=list, description="Volume mounts"
    )
    volumes: List[Volume] = Field(default_factory=list, description="Volumes")

    # Labels and annotations
    labels: Dict[str, str] = Field(default_factory=dict, description="Additional labels")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Pod annotations")

    # Security
    security_context: SecurityContext = Field(
        default_factory=SecurityContext, description="Security context"
    )

    # Service and networking
    service: Service = Field(description="Service configuration")
    ingress: Ingress = Field(default_factory=Ingress, description="Ingress configuration")
    network_policy: NetworkPolicy = Field(
        default_factory=NetworkPolicy, description="Network policy"
    )
    service_mesh: ServiceMesh = Field(
        default_factory=ServiceMesh, description="Service mesh configuration"
    )

    # Monitoring
    monitoring: Monitoring = Field(
        default_factory=Monitoring, description="Monitoring configuration"
    )


class EnvironmentOverride(BaseModel):
    """Environment-specific overrides."""

    ha: Optional[HAConfig] = Field(default=None, description="HA overrides")
    scalability: Optional[ScalabilityConfig] = Field(
        default=None, description="Scalability overrides"
    )
    spec: Optional[Dict[str, Any]] = Field(
        default=None, description="Spec overrides (partial)"
    )
    resources: Optional[Resources] = Field(default=None, description="Resource overrides")
    image: Optional[str] = Field(default=None, description="Image override")
    replicas: Optional[int] = Field(default=None, description="Replica override")
    env: Optional[List[EnvVar]] = Field(default=None, description="Additional env vars")


class EnvironmentConfig(BaseModel):
    """Configuration for a specific environment."""

    name: str = Field(description="Environment name (dev, staging, prod, etc.)")
    overrides: EnvironmentOverride = Field(
        default_factory=EnvironmentOverride, description="Environment-specific overrides"
    )


class MicroserviceConfig(BaseModel):
    """Complete microservice configuration with HA, scalability, and environments."""

    api_version: str = Field(
        default="k8s-template-engine.io/v1", description="Config API version"
    )
    kind: str = Field(default="MicroserviceConfig", description="Config kind")

    # Core configuration
    spec: MicroserviceSpec = Field(description="Microservice specification")
    ha: HAConfig = Field(default_factory=HAConfig, description="HA configuration")
    scalability: ScalabilityConfig = Field(
        default_factory=ScalabilityConfig, description="Scalability configuration"
    )

    # Environments
    environments: List[EnvironmentConfig] = Field(
        default_factory=list, description="Environment-specific configurations"
    )

    @field_validator("environments")
    @classmethod
    def validate_unique_environment_names(
        cls, v: List[EnvironmentConfig]
    ) -> List[EnvironmentConfig]:
        """Ensure environment names are unique."""
        names = [env.name for env in v]
        if len(names) != len(set(names)):
            raise ValueError("Environment names must be unique")
        return v

    def get_environment_config(self, env_name: str) -> Optional[EnvironmentConfig]:
        """Get configuration for a specific environment."""
        for env in self.environments:
            if env.name == env_name:
                return env
        return None
