"""
Configuration Loader Module
Loads and manages configuration files in various formats.
"""

import os
import json
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from src.parsers.yaml_parser import YamlParser
from src.validators.schema_validator import SchemaValidator


class ConfigLoader:
    """Loads configuration files from disk and validates them."""
    
    def __init__(self, config_path: str, schema_path: Optional[str] = None):
        self.config_path = Path(config_path)
        self.schema_path = Path(schema_path) if schema_path else None
        self.parsers = {
            '.yaml': YamlParser(),
            '.yml': YamlParser(),
            '.json': self._load_json,
        }
        self.validator = SchemaValidator()
        self.cache = {}
    
    def load(self, validate: bool = True) -> Dict[str, Any]:
        """Load configuration from file."""
        if self.config_path in self.cache:
            return self.cache[self.config_path]
        
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        extension = self.config_path.suffix.lower()
        if extension not in self.parsers:
            raise ValueError(f"Unsupported config format: {extension}")
        
        parser = self.parsers[extension]
        if callable(parser):
            config = parser()
        else:
            config = parser.parse(self.config_path)
        
        # Validate against schema if provided
        if validate and self.schema_path and self.schema_path.exists():
            self.validator.validate(config, self.schema_path)
        
        # Process environment variables
        config = self._process_env_vars(config)
        
        self.cache[self.config_path] = config
        return config
    
    def reload(self) -> Dict[str, Any]:
        """Clear cache and reload configuration."""
        if self.config_path in self.cache:
            del self.cache[self.config_path]
        return self.load()
    
    def _load_json(self) -> Dict[str, Any]:
        """Load JSON configuration file."""
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _process_env_vars(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Process environment variable placeholders in configuration."""
        import re
        
        def replace_env_vars(obj):
            if isinstance(obj, dict):
                return {k: replace_env_vars(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [replace_env_vars(item) for item in obj]
            elif isinstance(obj, str):
                # Match ${VAR_NAME:default_value} pattern
                match = re.match(r'^\${([^:]+):?([^}]*)}', obj)
                if match:
                    var_name, default_value = match.groups()
                    return os.getenv(var_name, default_value)
            return obj
        
        return replace_env_vars(config)


class ConfigManager:
    """Manages multiple configuration files."""
    
    def __init__(self):
        self.loaders = {}
        self.configs = {}
    
    def add_config(self, name: str, config_path: str, schema_path: Optional[str] = None):
        """Add a configuration file to manage."""
        self.loaders[name] = ConfigLoader(config_path, schema_path)
    
    def get_config(self, name: str) -> Dict[str, Any]:
        """Get configuration by name."""
        if name not in self.loaders:
            raise KeyError(f"Config not found: {name}")
        
        if name not in self.configs:
            self.configs[name] = self.loaders[name].load()
        
        return self.configs[name]
    
    def reload_all(self):
        """Reload all configurations."""
        self.configs.clear()
        for name in self.loaders:
            self.configs[name] = self.loaders[name].reload()