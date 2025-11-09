"""MCP Server for K8s Template Engine."""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from k8s_template_engine.engine import TemplateEngine
from k8s_template_engine.models import MicroserviceConfig
from k8s_template_engine.schema_export import SchemaExporter


# Initialize the MCP server
app = Server("k8s-template-engine")

# Global template engine instance
template_engine = TemplateEngine()


@app.list_tools()
async def list_tools() -> List[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="generate_k8s_manifests",
            description=(
                "Generate Kubernetes manifests from a microservice configuration YAML file. "
                "Supports HA, scalability, and environment-specific overrides."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "config_path": {
                        "type": "string",
                        "description": "Path to the microservice configuration YAML file",
                    },
                    "environment": {
                        "type": "string",
                        "description": (
                            "Optional environment name to apply overrides (e.g., dev, staging, prod)"
                        ),
                    },
                    "output_dir": {
                        "type": "string",
                        "description": (
                            "Optional directory to save generated manifests. "
                            "If not provided, returns manifests as text."
                        ),
                    },
                    "output_format": {
                        "type": "string",
                        "enum": ["yaml", "json"],
                        "description": "Output format for manifests (default: yaml)",
                        "default": "yaml",
                    },
                },
                "required": ["config_path"],
            },
        ),
        Tool(
            name="validate_k8s_config",
            description=(
                "Validate a microservice configuration YAML file against the schema. "
                "Returns validation errors if any."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "config_path": {
                        "type": "string",
                        "description": "Path to the microservice configuration YAML file",
                    },
                },
                "required": ["config_path"],
            },
        ),
        Tool(
            name="list_environments",
            description="List all environments defined in a microservice configuration.",
            inputSchema={
                "type": "object",
                "properties": {
                    "config_path": {
                        "type": "string",
                        "description": "Path to the microservice configuration YAML file",
                    },
                },
                "required": ["config_path"],
            },
        ),
        Tool(
            name="export_json_schema",
            description=(
                "Export the JSON Schema for microservice configuration. "
                "Can be used for YAML LSP support in IDEs."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "output_path": {
                        "type": "string",
                        "description": "Path to save the JSON schema file",
                    },
                },
                "required": ["output_path"],
            },
        ),
        Tool(
            name="get_config_info",
            description=(
                "Get detailed information about a microservice configuration, "
                "including HA settings, scalability, and resources."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "config_path": {
                        "type": "string",
                        "description": "Path to the microservice configuration YAML file",
                    },
                    "environment": {
                        "type": "string",
                        "description": "Optional environment to show merged configuration",
                    },
                },
                "required": ["config_path"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[TextContent]:
    """Handle tool calls."""
    try:
        if name == "generate_k8s_manifests":
            return await generate_k8s_manifests(arguments)
        elif name == "validate_k8s_config":
            return await validate_k8s_config(arguments)
        elif name == "list_environments":
            return await list_environments(arguments)
        elif name == "export_json_schema":
            return await export_json_schema(arguments)
        elif name == "get_config_info":
            return await get_config_info(arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def generate_k8s_manifests(arguments: Dict[str, Any]) -> List[TextContent]:
    """Generate Kubernetes manifests."""
    config_path = Path(arguments["config_path"])
    environment = arguments.get("environment")
    output_dir = arguments.get("output_dir")
    output_format = arguments.get("output_format", "yaml")

    # Load configuration
    config = template_engine.load_config(config_path)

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
        return [TextContent(type="text", text=result)]

    # Return manifests as text
    result = f"Generated {len(manifests)} manifests:\n\n"
    for resource_type, content in manifests.items():
        result += f"--- {resource_type} ---\n{content}\n\n"

    return [TextContent(type="text", text=result)]


async def validate_k8s_config(arguments: Dict[str, Any]) -> List[TextContent]:
    """Validate a microservice configuration."""
    config_path = Path(arguments["config_path"])

    try:
        config = template_engine.load_config(config_path)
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
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    except Exception as e:
        result = {"valid": False, "error": str(e)}
        return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def list_environments(arguments: Dict[str, Any]) -> List[TextContent]:
    """List environments in a configuration."""
    config_path = Path(arguments["config_path"])

    config = template_engine.load_config(config_path)
    environments = [env.name for env in config.environments]

    result = {
        "environments": environments,
        "count": len(environments),
    }

    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def export_json_schema(arguments: Dict[str, Any]) -> List[TextContent]:
    """Export JSON schema."""
    output_path = Path(arguments["output_path"])

    schema = SchemaExporter.export_json_schema(output_path)

    result = f"JSON Schema exported to {output_path}\n\n"
    result += f"Schema has {len(schema.get('properties', {}))} top-level properties"

    return [TextContent(type="text", text=result)]


async def get_config_info(arguments: Dict[str, Any]) -> List[TextContent]:
    """Get detailed configuration information."""
    config_path = Path(arguments["config_path"])
    environment = arguments.get("environment")

    config = template_engine.load_config(config_path)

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

    return [TextContent(type="text", text=json.dumps(info, indent=2))]


def main():
    """Run the MCP server."""
    import asyncio

    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(run())


if __name__ == "__main__":
    main()
