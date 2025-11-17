"""MCP Server for K8s Template Engine using FastMCP."""

import json
from pathlib import Path
from typing import Optional

from fastmcp import FastMCP

from k8s_template_engine.engine import TemplateEngine
from k8s_template_engine.schema_export import SchemaExporter


# Initialize FastMCP server
mcp = FastMCP("k8s-template-engine")

# Global template engine instance
template_engine = TemplateEngine()


@mcp.tool()
def generate_k8s_manifests(
    config_path: str,
    environment: Optional[str] = None,
    output_dir: Optional[str] = None,
    output_format: str = "yaml",
) -> str:
    """Generate Kubernetes manifests from a microservice configuration YAML file.

    Supports HA, scalability, and environment-specific overrides.

    Args:
        config_path: Path to the microservice configuration YAML file
        environment: Optional environment name to apply overrides (e.g., dev, staging, prod)
        output_dir: Optional directory to save generated manifests. If not provided, returns manifests as text
        output_format: Output format for manifests (yaml or json, default: yaml)

    Returns:
        Generated manifests or file paths
    """
    # Load configuration
    config = template_engine.load_config(Path(config_path))

    # Generate manifests
    manifests = template_engine.generate_manifests(
        config, environment=environment, output_format=output_format
    )

    # Save to directory if requested
    if output_dir:
        output_path = Path(output_dir)
        created_files = template_engine.save_manifests(
            manifests, output_path, environment=environment
        )
        result = f"Generated {len(manifests)} manifests:\n"
        result += "\n".join(f"  - {f}" for f in created_files)
        return result

    # Return manifests as text
    result = f"Generated {len(manifests)} manifests:\n\n"
    for resource_type, content in manifests.items():
        result += f"--- {resource_type} ---\n{content}\n\n"

    return result


@mcp.tool()
def validate_k8s_config(config_path: str) -> str:
    """Validate a microservice configuration YAML file against the schema.

    Returns validation errors if any.

    Args:
        config_path: Path to the microservice configuration YAML file

    Returns:
        Validation result as JSON string
    """
    try:
        config = template_engine.load_config(Path(config_path))
        result = {
            "valid": True,
            "message": "Configuration is valid",
            "config_summary": {
                "name": config.spec.name,
                "namespace": config.spec.namespace,
                "image": config.spec.image,
                "replicas": config.ha.replicas,
                "environments": [env.name for env in config.environments],
            },
        }
        return json.dumps(result, indent=2)
    except Exception as e:
        result = {"valid": False, "error": str(e)}
        return json.dumps(result, indent=2)


@mcp.tool()
def list_environments(config_path: str) -> str:
    """List all environments defined in a microservice configuration.

    Args:
        config_path: Path to the microservice configuration YAML file

    Returns:
        List of environments as JSON string
    """
    config = template_engine.load_config(Path(config_path))
    environments = [env.name for env in config.environments]

    result = {
        "environments": environments,
        "count": len(environments),
    }

    return json.dumps(result, indent=2)


@mcp.tool()
def export_json_schema(output_path: str) -> str:
    """Export the JSON Schema for microservice configuration.

    Can be used for YAML LSP support in IDEs.

    Args:
        output_path: Path to save the JSON schema file

    Returns:
        Success message with schema information
    """
    schema = SchemaExporter.export_json_schema(Path(output_path))

    result = f"JSON Schema exported to {output_path}\n\n"
    result += f"Schema has {len(schema.get('properties', {}))} top-level properties"

    return result


@mcp.tool()
def get_config_info(config_path: str, environment: Optional[str] = None) -> str:
    """Get detailed information about a microservice configuration.

    Includes HA settings, scalability, and resources.

    Args:
        config_path: Path to the microservice configuration YAML file
        environment: Optional environment to show merged configuration

    Returns:
        Configuration information as JSON string
    """
    config = template_engine.load_config(Path(config_path))

    # Apply environment overrides if requested
    if environment:
        config = template_engine.merge_environment_overrides(config, environment)

    info = {
        "name": config.spec.name,
        "namespace": config.spec.namespace,
        "image": config.spec.image,
        "high_availability": {
            "replicas": config.ha.replicas,
            "pod_disruption_budget": config.ha.pod_disruption_budget.enabled,
            "anti_affinity": config.ha.anti_affinity,
            "topology_spread": config.ha.topology_spread,
        },
        "scalability": {
            "hpa": {
                "enabled": config.scalability.horizontal_pod_autoscaler.enabled,
                "min_replicas": config.scalability.horizontal_pod_autoscaler.min_replicas,
                "max_replicas": config.scalability.horizontal_pod_autoscaler.max_replicas,
            },
            "vpa": {
                "enabled": config.scalability.vertical_pod_autoscaler.enabled,
                "update_mode": config.scalability.vertical_pod_autoscaler.update_mode,
            },
        },
        "resources": {
            "requests": {
                "cpu": config.spec.resources.requests.cpu,
                "memory": config.spec.resources.requests.memory,
            },
            "limits": {
                "cpu": config.spec.resources.limits.cpu,
                "memory": config.spec.resources.limits.memory,
            },
        },
        "networking": {
            "service_enabled": config.spec.service.enabled,
            "ingress_enabled": config.spec.ingress.enabled,
            "network_policy_enabled": config.spec.network_policy.enabled,
            "service_mesh_enabled": config.spec.service_mesh.enabled,
        },
        "monitoring": {
            "enabled": config.spec.monitoring.enabled,
            "prometheus_scrape": config.spec.monitoring.prometheus_scrape,
            "service_monitor": config.spec.monitoring.service_monitor,
        },
        "environments": [env.name for env in config.environments],
    }

    if environment:
        info["applied_environment"] = environment

    return json.dumps(info, indent=2)


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
