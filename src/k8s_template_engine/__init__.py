"""K8s Template Engine - A Kubernetes template engine for microservices."""

__version__ = "0.1.0"

from k8s_template_engine.models import (
    MicroserviceConfig,
    EnvironmentConfig,
    HAConfig,
    ScalabilityConfig,
)
from k8s_template_engine.engine import TemplateEngine

__all__ = [
    "MicroserviceConfig",
    "EnvironmentConfig",
    "HAConfig",
    "ScalabilityConfig",
    "TemplateEngine",
]
