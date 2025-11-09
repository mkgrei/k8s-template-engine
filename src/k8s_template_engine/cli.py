"""CLI for K8s Template Engine."""

import argparse
import sys
from pathlib import Path

from k8s_template_engine.engine import TemplateEngine
from k8s_template_engine.schema_export import SchemaExporter


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="K8s Template Engine - Generate Kubernetes manifests from YAML configuration"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Generate command
    generate_parser = subparsers.add_parser(
        "generate", help="Generate Kubernetes manifests"
    )
    generate_parser.add_argument(
        "config", type=Path, help="Path to microservice configuration YAML"
    )
    generate_parser.add_argument(
        "-e", "--environment", type=str, help="Environment to apply (dev, staging, prod, etc.)"
    )
    generate_parser.add_argument(
        "-o", "--output-dir", type=Path, help="Output directory for manifests"
    )
    generate_parser.add_argument(
        "-f",
        "--format",
        choices=["yaml", "json"],
        default="yaml",
        help="Output format (default: yaml)",
    )
    generate_parser.add_argument(
        "-t", "--template-dir", type=Path, help="Custom template directory"
    )

    # Validate command
    validate_parser = subparsers.add_parser(
        "validate", help="Validate microservice configuration"
    )
    validate_parser.add_argument(
        "config", type=Path, help="Path to microservice configuration YAML"
    )

    # Info command
    info_parser = subparsers.add_parser(
        "info", help="Show configuration information"
    )
    info_parser.add_argument(
        "config", type=Path, help="Path to microservice configuration YAML"
    )
    info_parser.add_argument(
        "-e", "--environment", type=str, help="Environment to apply"
    )

    # Export schema command
    export_parser = subparsers.add_parser(
        "export-schema", help="Export JSON Schema for IDE support"
    )
    export_parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("."),
        help="Output directory for schema files (default: current directory)",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "generate":
            handle_generate(args)
        elif args.command == "validate":
            handle_validate(args)
        elif args.command == "info":
            handle_info(args)
        elif args.command == "export-schema":
            handle_export_schema(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def handle_generate(args):
    """Handle generate command."""
    engine = TemplateEngine(template_dir=args.template_dir)

    # Load configuration
    print(f"Loading configuration from {args.config}...")
    config = engine.load_config(args.config)

    # Generate manifests
    env_msg = f" for environment '{args.environment}'" if args.environment else ""
    print(f"Generating manifests{env_msg}...")
    manifests = engine.generate_manifests(
        config, environment=args.environment, output_format=args.format
    )

    # Save or print manifests
    if args.output_dir:
        created_files = engine.save_manifests(
            manifests, args.output_dir, environment=args.environment
        )
        print(f"\nGenerated {len(created_files)} manifest files:")
        for filepath in created_files:
            print(f"  - {filepath}")
    else:
        print("\n" + "=" * 80)
        for resource_type, content in manifests.items():
            print(f"\n--- {resource_type.upper()} ---\n")
            print(content)
            print("\n" + "=" * 80)

    print("\nSuccess!")


def handle_validate(args):
    """Handle validate command."""
    engine = TemplateEngine()

    print(f"Validating configuration {args.config}...")
    config = engine.load_config(args.config)

    print("\nConfiguration is valid!")
    print(f"\nSummary:")
    print(f"  Name: {config.spec.name}")
    print(f"  Namespace: {config.spec.namespace}")
    print(f"  Image: {config.spec.image}")
    print(f"  Replicas: {config.ha.replicas}")
    print(f"  Environments: {', '.join(env.name for env in config.environments)}")


def handle_info(args):
    """Handle info command."""
    engine = TemplateEngine()

    # Load configuration
    config = engine.load_config(args.config)

    # Apply environment overrides if requested
    if args.environment:
        print(f"Applying environment: {args.environment}")
        config = engine.merge_environment_overrides(config, args.environment)

    print(f"\nMicroservice: {config.spec.name}")
    print(f"Namespace: {config.spec.namespace}")
    print(f"Image: {config.spec.image}")

    print(f"\nHigh Availability:")
    print(f"  Replicas: {config.ha.replicas}")
    print(f"  Pod Disruption Budget: {config.ha.pod_disruption_budget.enabled}")
    print(f"  Anti-affinity: {config.ha.anti_affinity}")
    print(f"  Topology Spread: {config.ha.topology_spread}")

    print(f"\nScalability:")
    hpa = config.scalability.horizontal_pod_autoscaler
    print(f"  HPA Enabled: {hpa.enabled}")
    if hpa.enabled:
        print(f"    Min Replicas: {hpa.min_replicas}")
        print(f"    Max Replicas: {hpa.max_replicas}")
        print(f"    Target CPU: {hpa.target_cpu_utilization}%")

    vpa = config.scalability.vertical_pod_autoscaler
    print(f"  VPA Enabled: {vpa.enabled}")
    if vpa.enabled:
        print(f"    Update Mode: {vpa.update_mode}")

    print(f"\nResources:")
    print(f"  Requests: CPU={config.spec.resources.requests.cpu}, "
          f"Memory={config.spec.resources.requests.memory}")
    print(f"  Limits: CPU={config.spec.resources.limits.cpu}, "
          f"Memory={config.spec.resources.limits.memory}")

    print(f"\nNetworking:")
    print(f"  Service: {config.spec.service.enabled}")
    print(f"  Ingress: {config.spec.ingress.enabled}")
    print(f"  Network Policy: {config.spec.network_policy.enabled}")
    print(f"  Service Mesh: {config.spec.service_mesh.enabled}")

    print(f"\nMonitoring:")
    print(f"  Enabled: {config.spec.monitoring.enabled}")
    print(f"  Prometheus: {config.spec.monitoring.prometheus_scrape}")
    print(f"  ServiceMonitor: {config.spec.monitoring.service_monitor}")

    if config.environments:
        print(f"\nEnvironments: {', '.join(env.name for env in config.environments)}")


def handle_export_schema(args):
    """Handle export-schema command."""
    print(f"Exporting JSON Schema to {args.output_dir}...")
    SchemaExporter.export_all_schemas(args.output_dir)
    print("\nSuccess!")


if __name__ == "__main__":
    main()
