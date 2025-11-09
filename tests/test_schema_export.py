"""Tests for schema export functionality."""

import json
from pathlib import Path

import pytest

from k8s_template_engine.schema_export import SchemaExporter


def test_export_json_schema(tmp_path):
    """Test exporting JSON schema."""
    output_path = tmp_path / "schema.json"

    schema = SchemaExporter.export_json_schema(output_path)

    # Check file was created
    assert output_path.exists()

    # Check schema structure
    assert "$schema" in schema
    assert "title" in schema
    assert "description" in schema
    assert "properties" in schema

    # Verify file content
    with open(output_path) as f:
        loaded_schema = json.load(f)
        assert loaded_schema == schema


def test_export_yaml_language_server_config(tmp_path):
    """Test exporting YAML language server config."""
    schema_path = Path("./schema.json")
    output_path = tmp_path / "yaml-ls.json"

    config = SchemaExporter.export_yaml_language_server_config(schema_path, output_path)

    # Check file was created
    assert output_path.exists()

    # Check config structure
    assert "yaml.schemas" in config
    assert str(schema_path) in config["yaml.schemas"]
    assert config["yaml.completion"] is True
    assert config["yaml.validate"] is True


def test_export_vscode_settings(tmp_path):
    """Test exporting VS Code settings."""
    schema_path = Path("./schema.json")
    output_path = tmp_path / "vscode-settings.json"

    settings = SchemaExporter.export_vscode_settings(schema_path, output_path)

    # Check file was created
    assert output_path.exists()

    # Check settings structure
    assert "yaml.schemas" in settings
    assert str(schema_path) in settings["yaml.schemas"]
    assert "yaml.customTags" in settings


def test_export_all_schemas(tmp_path, capsys):
    """Test exporting all schema files."""
    SchemaExporter.export_all_schemas(tmp_path)

    # Check all files were created
    schema_dir = tmp_path / "schemas"
    assert (schema_dir / "microservice-config.schema.json").exists()
    assert (schema_dir / "yaml-language-server.json").exists()
    assert (schema_dir / "vscode-settings.json").exists()

    # Check output message
    captured = capsys.readouterr()
    assert "Schema files exported" in captured.out
    assert "JSON Schema:" in captured.out
