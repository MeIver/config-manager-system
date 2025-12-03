# Config Manager System

A flexible configuration management system for handling application settings.

## Features
- Multiple configuration format support (YAML, JSON, TOML)
- Schema validation for configuration files
- Environment variable integration
- Hot reload capability

## Installation
pip install -e .

## Usage
from src.config_loader import ConfigLoader

loader = ConfigLoader("configs/app_config.yaml")
config = loader.load()

## Configuration Examples
See the configs/ directory for example configuration files.

## Testing
pytest tests/

**pyproject.toml 内容：**
```toml
[project]
name = "config-manager-system"
version = "1.0.0"
description = "A flexible configuration management system"
authors = [
    {name = "Dev Team", email = "dev@example.com"}
]
dependencies = [
    "PyYAML>=6.0",
    "jsonschema>=4.0.0",
    "python-dotenv>=1.0.0"
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0"
]

[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"