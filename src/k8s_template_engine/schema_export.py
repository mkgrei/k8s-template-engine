"""YAML LSP schema export functionality."""

import json
from pathlib import Path
from typing import Any, Dict

from k8s_template_engine.models import MicroserviceConfig


class SchemaExporter:
    """Export Pydantic models as JSON Schema for YAML LSP support."""

    @staticmethod
    def export_json_schema(output_path: Path) -> Dict[str, Any]:
        """Export MicroserviceConfig schema as JSON Schema.

        Args:
            output_path: Path to save the JSON schema file

        Returns:
            The generated JSON schema as a dictionary
        """
        # Generate JSON schema from Pydantic model
        schema = MicroserviceConfig.model_json_schema()

        # Add YAML-specific metadata
        schema["$schema"] = "http://json-schema.org/draft-07/schema#"
        schema["title"] = "Kubernetes Microservice Configuration"
        schema["description"] = (
            "Configuration schema for Kubernetes microservices with HA and scalability support"
        )

        # Save to file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(schema, f, indent=2)

        return schema

    @staticmethod
    def export_yaml_language_server_config(
        schema_path: Path, output_path: Path, glob_pattern: str = "*.microservice.yaml"
    ) -> Dict[str, Any]:
        """Export YAML language server configuration.

        This creates a configuration file that can be used by yaml-language-server
        to enable autocomplete and validation for microservice YAML files.

        Args:
            schema_path: Path to the JSON schema file (relative or absolute)
            output_path: Path to save the language server config
            glob_pattern: Glob pattern for matching YAML files

        Returns:
            The generated configuration as a dictionary
        """
        config = {
            "yaml.schemas": {
                str(schema_path): glob_pattern
            },
            "yaml.completion": True,
            "yaml.hover": True,
            "yaml.validate": True,
            "yaml.format.enable": True,
        }

        # Save to file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(config, f, indent=2)

        return config

    @staticmethod
    def export_vscode_settings(
        schema_path: Path, output_path: Path, glob_pattern: str = "*.microservice.yaml"
    ) -> Dict[str, Any]:
        """Export VS Code settings for YAML LSP.

        Args:
            schema_path: Path to the JSON schema file (relative or absolute)
            output_path: Path to save VS Code settings
            glob_pattern: Glob pattern for matching YAML files

        Returns:
            The generated VS Code settings as a dictionary
        """
        settings = {
            "yaml.schemas": {
                str(schema_path): glob_pattern
            },
            "yaml.customTags": [
                "!ENV scalar",
                "!ENV sequence",
                "!Base64 scalar",
            ],
        }

        # Save to file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(settings, f, indent=2)

        return settings

    @staticmethod
    def export_all_schemas(base_dir: Path) -> None:
        """Export all schema files for IDE support.

        This creates:
        - JSON Schema file
        - YAML language server config
        - VS Code settings

        Args:
            base_dir: Base directory for schema exports
        """
        schema_dir = base_dir / "schemas"
        schema_path = schema_dir / "microservice-config.schema.json"

        # Export JSON schema
        SchemaExporter.export_json_schema(schema_path)

        # Export YAML language server config
        yaml_ls_config_path = schema_dir / "yaml-language-server.json"
        SchemaExporter.export_yaml_language_server_config(
            schema_path, yaml_ls_config_path
        )

        # Export VS Code settings
        vscode_settings_path = schema_dir / "vscode-settings.json"
        SchemaExporter.export_vscode_settings(schema_path, vscode_settings_path)

        print(f"Schema files exported to {schema_dir}:")
        print(f"  - JSON Schema: {schema_path}")
        print(f"  - YAML LS Config: {yaml_ls_config_path}")
        print(f"  - VS Code Settings: {vscode_settings_path}")
        print("\nTo use in VS Code:")
        print(f"  1. Copy {vscode_settings_path} content to .vscode/settings.json")
        print(f"  2. Install 'YAML' extension by Red Hat")
        print(f"  3. Use *.microservice.yaml for your config files")
