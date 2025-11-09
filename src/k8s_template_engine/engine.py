"""Template engine for generating Kubernetes manifests."""

import copy
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from jinja2 import Environment, FileSystemLoader, Template

from k8s_template_engine.models import (
    EnvironmentConfig,
    HAConfig,
    MicroserviceConfig,
    ScalabilityConfig,
)


class TemplateEngine:
    """Engine for processing microservice templates and generating K8s manifests."""

    def __init__(self, template_dir: Optional[Path] = None):
        """Initialize the template engine.

        Args:
            template_dir: Directory containing Jinja2 templates. If None, uses built-in templates.
        """
        self.template_dir = template_dir or Path(__file__).parent / "templates"
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def load_config(self, config_path: Path) -> MicroserviceConfig:
        """Load and validate a microservice configuration from YAML.

        Args:
            config_path: Path to the YAML configuration file

        Returns:
            Validated MicroserviceConfig object

        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config is invalid
        """
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, "r") as f:
            config_data = yaml.safe_load(f)

        return MicroserviceConfig(**config_data)

    def merge_environment_overrides(
        self, config: MicroserviceConfig, environment: str
    ) -> MicroserviceConfig:
        """Merge environment-specific overrides into the base configuration.

        Args:
            config: Base microservice configuration
            environment: Environment name to apply

        Returns:
            New MicroserviceConfig with overrides applied

        Raises:
            ValueError: If environment doesn't exist
        """
        env_config = config.get_environment_config(environment)
        if not env_config:
            raise ValueError(f"Environment '{environment}' not found in configuration")

        # Deep copy to avoid modifying original
        merged_config = config.model_copy(deep=True)
        overrides = env_config.overrides

        # Apply HA overrides
        if overrides.ha:
            merged_config.ha = self._merge_ha_config(merged_config.ha, overrides.ha)

        # Apply scalability overrides
        if overrides.scalability:
            merged_config.scalability = self._merge_scalability_config(
                merged_config.scalability, overrides.scalability
            )

        # Apply spec overrides
        if overrides.spec:
            self._deep_merge_dict(
                merged_config.spec.model_dump(exclude_unset=True), overrides.spec
            )
            # Re-validate after merge
            spec_dict = merged_config.spec.model_dump()
            self._deep_merge_dict(spec_dict, overrides.spec)
            merged_config.spec = type(merged_config.spec)(**spec_dict)

        # Apply direct overrides
        if overrides.resources:
            merged_config.spec.resources = overrides.resources

        if overrides.image:
            merged_config.spec.image = overrides.image

        if overrides.replicas is not None:
            merged_config.ha.replicas = overrides.replicas

        if overrides.env:
            # Merge environment variables
            env_dict = {e.name: e for e in merged_config.spec.env}
            for new_env in overrides.env:
                env_dict[new_env.name] = new_env
            merged_config.spec.env = list(env_dict.values())

        return merged_config

    def _merge_ha_config(self, base: HAConfig, override: HAConfig) -> HAConfig:
        """Merge HA configurations."""
        merged_dict = base.model_dump()
        override_dict = override.model_dump(exclude_unset=True)
        self._deep_merge_dict(merged_dict, override_dict)
        return HAConfig(**merged_dict)

    def _merge_scalability_config(
        self, base: ScalabilityConfig, override: ScalabilityConfig
    ) -> ScalabilityConfig:
        """Merge scalability configurations."""
        merged_dict = base.model_dump()
        override_dict = override.model_dump(exclude_unset=True)
        self._deep_merge_dict(merged_dict, override_dict)
        return ScalabilityConfig(**merged_dict)

    def _deep_merge_dict(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """Deep merge override dict into base dict (in-place).

        Args:
            base: Base dictionary (modified in-place)
            override: Override dictionary
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge_dict(base[key], value)
            else:
                base[key] = value

    def generate_manifests(
        self,
        config: MicroserviceConfig,
        environment: Optional[str] = None,
        output_format: str = "yaml",
    ) -> Dict[str, str]:
        """Generate Kubernetes manifests from configuration.

        Args:
            config: Microservice configuration
            environment: Optional environment name to apply overrides
            output_format: Output format ('yaml' or 'json')

        Returns:
            Dictionary mapping resource type to manifest content

        Raises:
            ValueError: If environment doesn't exist or output format is invalid
        """
        if environment:
            config = self.merge_environment_overrides(config, environment)

        if output_format not in ("yaml", "json"):
            raise ValueError(f"Invalid output format: {output_format}")

        manifests = {}

        # Generate Deployment
        manifests["deployment"] = self._render_deployment(config)

        # Generate Service (if enabled)
        if config.spec.service.enabled:
            manifests["service"] = self._render_service(config)

        # Generate Ingress (if enabled)
        if config.spec.ingress.enabled:
            manifests["ingress"] = self._render_ingress(config)

        # Generate HPA (if enabled)
        if config.scalability.horizontal_pod_autoscaler.enabled:
            manifests["hpa"] = self._render_hpa(config)

        # Generate VPA (if enabled)
        if config.scalability.vertical_pod_autoscaler.enabled:
            manifests["vpa"] = self._render_vpa(config)

        # Generate PDB (if enabled)
        if config.ha.pod_disruption_budget.enabled:
            manifests["pdb"] = self._render_pdb(config)

        # Generate NetworkPolicy (if enabled)
        if config.spec.network_policy.enabled:
            manifests["networkpolicy"] = self._render_network_policy(config)

        # Generate ServiceMonitor (if enabled)
        if config.spec.monitoring.enabled and config.spec.monitoring.service_monitor:
            manifests["servicemonitor"] = self._render_service_monitor(config)

        # Convert to JSON if requested
        if output_format == "json":
            import json

            manifests = {k: json.dumps(yaml.safe_load(v), indent=2) for k, v in manifests.items()}

        return manifests

    def _render_deployment(self, config: MicroserviceConfig) -> str:
        """Render Deployment manifest."""
        template = self.jinja_env.get_template("deployment.yaml.j2")
        return template.render(config=config)

    def _render_service(self, config: MicroserviceConfig) -> str:
        """Render Service manifest."""
        template = self.jinja_env.get_template("service.yaml.j2")
        return template.render(config=config)

    def _render_ingress(self, config: MicroserviceConfig) -> str:
        """Render Ingress manifest."""
        template = self.jinja_env.get_template("ingress.yaml.j2")
        return template.render(config=config)

    def _render_hpa(self, config: MicroserviceConfig) -> str:
        """Render HorizontalPodAutoscaler manifest."""
        template = self.jinja_env.get_template("hpa.yaml.j2")
        return template.render(config=config)

    def _render_vpa(self, config: MicroserviceConfig) -> str:
        """Render VerticalPodAutoscaler manifest."""
        template = self.jinja_env.get_template("vpa.yaml.j2")
        return template.render(config=config)

    def _render_pdb(self, config: MicroserviceConfig) -> str:
        """Render PodDisruptionBudget manifest."""
        template = self.jinja_env.get_template("pdb.yaml.j2")
        return template.render(config=config)

    def _render_network_policy(self, config: MicroserviceConfig) -> str:
        """Render NetworkPolicy manifest."""
        template = self.jinja_env.get_template("networkpolicy.yaml.j2")
        return template.render(config=config)

    def _render_service_monitor(self, config: MicroserviceConfig) -> str:
        """Render ServiceMonitor manifest."""
        template = self.jinja_env.get_template("servicemonitor.yaml.j2")
        return template.render(config=config)

    def save_manifests(
        self,
        manifests: Dict[str, str],
        output_dir: Path,
        environment: Optional[str] = None,
    ) -> List[Path]:
        """Save generated manifests to files.

        Args:
            manifests: Dictionary of manifests (from generate_manifests)
            output_dir: Directory to save manifests
            environment: Optional environment name for file naming

        Returns:
            List of created file paths
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        created_files = []

        for resource_type, content in manifests.items():
            env_suffix = f"-{environment}" if environment else ""
            filename = f"{resource_type}{env_suffix}.yaml"
            filepath = output_dir / filename

            with open(filepath, "w") as f:
                f.write(content)

            created_files.append(filepath)

        return created_files
