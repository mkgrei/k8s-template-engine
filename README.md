# K8s Template Engine

A comprehensive Kubernetes template engine for microservices with built-in support for High Availability (HA), scalability, and environment-specific configurations.

## Features

- **Declarative YAML Configuration**: Define your microservice configuration in a single YAML file
- **High Availability**: Built-in support for replicas, pod disruption budgets, anti-affinity, and topology spread
- **Auto-scaling**: Support for both Horizontal Pod Autoscaler (HPA) and Vertical Pod Autoscaler (VPA)
- **Environment Overrides**: Define environment-specific configurations (dev, staging, prod) in the same file
- **Security First**: Security contexts, network policies, and best practices built-in
- **Service Mesh Ready**: Istio integration support
- **Monitoring**: Prometheus metrics and ServiceMonitor CRD support
- **Type-Safe**: Pydantic models for configuration validation
- **IDE Support**: JSON Schema export for YAML LSP autocomplete and validation
- **MCP Server**: Model Context Protocol server for LLM integration

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd k8s-template-engine

# Install dependencies
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

## Quick Start

### 1. Create a Microservice Configuration

Create a YAML file (e.g., `my-api.microservice.yaml`):

```yaml
apiVersion: k8s-template-engine.io/v1
kind: MicroserviceConfig

spec:
  name: my-api
  namespace: default
  image: myregistry.io/my-api:1.0.0

  ports:
    - name: http
      containerPort: 8080
      protocol: TCP

  service:
    enabled: true
    type: ClusterIP
    ports:
      - name: http
        port: 80
        targetPort: 8080

ha:
  replicas: 3
  podDisruptionBudget:
    enabled: true
    minAvailable: 1

scalability:
  horizontalPodAutoscaler:
    enabled: true
    minReplicas: 2
    maxReplicas: 10
    targetCpuUtilization: 70

environments:
  - name: dev
    overrides:
      replicas: 1
      ha:
        replicas: 1
        podDisruptionBudget:
          enabled: false
      scalability:
        horizontalPodAutoscaler:
          enabled: false
```

### 2. Generate Kubernetes Manifests

```bash
# Generate manifests for development environment
k8s-template generate my-api.microservice.yaml -e dev -o ./manifests/dev

# Generate manifests for production
k8s-template generate my-api.microservice.yaml -e prod -o ./manifests/prod

# Generate and print to stdout
k8s-template generate my-api.microservice.yaml -e prod
```

### 3. Validate Configuration

```bash
k8s-template validate my-api.microservice.yaml
```

### 4. View Configuration Info

```bash
# View base configuration
k8s-template info my-api.microservice.yaml

# View with environment overrides applied
k8s-template info my-api.microservice.yaml -e prod
```

## Configuration Schema

### Core Specification (`spec`)

The `spec` section defines the core microservice configuration:

- **Basic Settings**: name, namespace, image, imagePullPolicy
- **Container Configuration**: command, args, ports, env, volumeMounts
- **Resources**: CPU and memory requests/limits
- **Health Checks**: liveness, readiness, and startup probes
- **Networking**: service, ingress, network policies
- **Security**: security contexts, capabilities
- **Monitoring**: Prometheus scraping, ServiceMonitor

### High Availability (`ha`)

The `ha` section configures high availability features:

- **replicas**: Number of pod replicas
- **podDisruptionBudget**: Minimum available pods during disruptions
- **antiAffinity**: Spread pods across nodes
- **topologySpread**: Distribute pods across zones/regions

### Scalability (`scalability`)

The `scalability` section configures auto-scaling:

#### Horizontal Pod Autoscaler (HPA)

- **minReplicas/maxReplicas**: Scaling boundaries
- **targetCpuUtilization**: CPU-based scaling threshold
- **targetMemoryUtilization**: Memory-based scaling threshold
- **customMetrics**: Custom metrics for scaling
- **scaleDownStabilizationSeconds**: Prevent flapping

#### Vertical Pod Autoscaler (VPA)

- **updateMode**: Auto, Recreate, Initial, or Off
- **minAllowed/maxAllowed**: Resource boundaries

### Environment Overrides (`environments`)

Define environment-specific configurations:

```yaml
environments:
  - name: dev
    overrides:
      replicas: 1
      image: myregistry.io/my-api:dev
      ha:
        replicas: 1
        podDisruptionBudget:
          enabled: false
      env:
        - name: LOG_LEVEL
          value: "debug"
```

## Examples

See the `examples/` directory for complete configuration examples:

- **simple-api.microservice.yaml**: Basic microservice with HA and HPA
- **advanced-api.microservice.yaml**: Advanced configuration with ingress, network policies, service mesh, and monitoring

## IDE Support (YAML LSP)

Enable autocomplete and validation in your IDE:

### 1. Export JSON Schema

```bash
k8s-template export-schema -o ./schemas
```

### 2. Configure VS Code

Add to `.vscode/settings.json`:

```json
{
  "yaml.schemas": {
    "./schemas/microservice-config.schema.json": "*.microservice.yaml"
  }
}
```

### 3. Install YAML Extension

Install the "YAML" extension by Red Hat in VS Code.

Now you'll get autocomplete, validation, and hover documentation for your microservice configuration files!

## MCP Server

The template engine includes an MCP (Model Context Protocol) server built with FastMCP for integration with LLMs and other tools.

### Start MCP Server

```bash
k8s-template-mcp
```

### Available MCP Tools

1. **generate_k8s_manifests**: Generate Kubernetes manifests from configuration
2. **validate_k8s_config**: Validate configuration schema
3. **list_environments**: List available environments
4. **export_json_schema**: Export JSON Schema
5. **get_config_info**: Get detailed configuration information

### MCP Configuration

Add to your MCP client configuration (e.g., Claude Desktop config):

```json
{
  "mcpServers": {
    "k8s-template-engine": {
      "command": "k8s-template-mcp",
      "description": "Kubernetes template engine for microservices"
    }
  }
}
```

### Using with Claude Code or Other MCP Clients

The FastMCP server automatically exposes all tools via the MCP protocol. Simply call the tools by name:

```python
# Example: Generate manifests
generate_k8s_manifests(
    config_path="my-api.microservice.yaml",
    environment="prod",
    output_dir="./manifests/prod"
)
```

## Architecture

```
k8s-template-engine/
├── src/k8s_template_engine/
│   ├── __init__.py
│   ├── models.py              # Pydantic models for configuration
│   ├── engine.py              # Core template engine
│   ├── cli.py                 # Command-line interface
│   ├── mcp_server.py          # MCP server implementation
│   ├── schema_export.py       # JSON Schema export
│   └── templates/             # Jinja2 templates
│       ├── deployment.yaml.j2
│       ├── service.yaml.j2
│       ├── ingress.yaml.j2
│       ├── hpa.yaml.j2
│       ├── vpa.yaml.j2
│       ├── pdb.yaml.j2
│       ├── networkpolicy.yaml.j2
│       └── servicemonitor.yaml.j2
├── examples/                  # Example configurations
├── tests/                     # Unit tests
└── pyproject.toml
```

## Generated Resources

The template engine can generate the following Kubernetes resources:

1. **Deployment**: Main application deployment with HA and security settings
2. **Service**: Service for pod discovery and load balancing
3. **Ingress**: External access with TLS support
4. **HorizontalPodAutoscaler**: CPU/memory-based auto-scaling
5. **VerticalPodAutoscaler**: Resource recommendation and auto-adjustment
6. **PodDisruptionBudget**: Maintain availability during disruptions
7. **NetworkPolicy**: Network access controls
8. **ServiceMonitor**: Prometheus monitoring integration

## Development

### Run Tests

```bash
pytest
```

### Type Checking

```bash
mypy src/
```

### Code Formatting

```bash
black src/ tests/
ruff check src/ tests/
```

## Best Practices

1. **Use Environment Overrides**: Keep all environment configurations in one file
2. **Enable Security Contexts**: Always run containers as non-root
3. **Configure Health Checks**: Define liveness, readiness, and startup probes
4. **Set Resource Limits**: Prevent resource starvation
5. **Enable PDB**: Maintain availability during node maintenance
6. **Use Anti-affinity**: Spread pods across failure domains
7. **Monitor Everything**: Enable Prometheus metrics
8. **Network Policies**: Restrict network access by default

## Configuration Reference

For a complete configuration reference, see the JSON Schema:

```bash
k8s-template export-schema
cat schemas/microservice-config.schema.json
```

Or use the `k8s-template info` command to explore a configuration file.

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Support

For issues and questions, please open a GitHub issue.
