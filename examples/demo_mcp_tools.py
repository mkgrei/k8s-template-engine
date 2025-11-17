#!/usr/bin/env python3
"""Example script demonstrating MCP server usage."""

import asyncio
from pathlib import Path

# This example shows how the MCP server tools can be called directly
# In production, these tools are exposed via the MCP protocol to LLM clients


def demonstrate_tools():
    """Demonstrate the MCP server tools."""
    from k8s_template_engine.mcp_server import (
        generate_k8s_manifests,
        validate_k8s_config,
        list_environments,
        get_config_info,
    )

    # Example config path
    config_path = "examples/simple-api.microservice.yaml"

    if not Path(config_path).exists():
        print(f"Example config not found at {config_path}")
        print("Run this from the repository root directory")
        return

    print("=" * 80)
    print("K8s Template Engine - MCP Server Tools Demo")
    print("=" * 80)

    # 1. Validate configuration
    print("\n1. Validating configuration...")
    result = validate_k8s_config(config_path)
    print(result)

    # 2. List environments
    print("\n2. Listing environments...")
    result = list_environments(config_path)
    print(result)

    # 3. Get config info
    print("\n3. Getting configuration info...")
    result = get_config_info(config_path)
    print(result)

    # 4. Get config info with environment
    print("\n4. Getting configuration info for 'prod' environment...")
    result = get_config_info(config_path, environment="prod")
    print(result)

    # 5. Generate manifests (print to stdout)
    print("\n5. Generating manifests...")
    result = generate_k8s_manifests(config_path, environment="dev")
    print(result[:500] + "\n... (truncated)")

    print("\n" + "=" * 80)
    print("Demo complete!")
    print("=" * 80)
    print("\nTo use with an MCP client (e.g., Claude Code):")
    print("1. Start the server: k8s-template-mcp")
    print("2. Configure your MCP client to connect to the server")
    print("3. Call the tools via the MCP protocol")


if __name__ == "__main__":
    demonstrate_tools()
