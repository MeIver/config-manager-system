"""
Schema Validator Module
Validates configuration files against JSON schemas.
"""

import json
import yaml
from pathlib import Path
from typing import Any, Dict
import jsonschema
from jsonschema import Draft7Validator


class SchemaValidator:
    """Validates configuration against JSON schemas."""
    
    def __init__(self):
        self.validators = {}
    
    def load_schema(self, schema_path: Path) -> Dict[str, Any]:
        """Load schema from file."""
        with open(schema_path, 'r', encoding='utf-8') as f:
            if schema_path.suffix.lower() in ['.yaml', '.yml']:
                return yaml.safe_load(f)
            else:  # Assume JSON
                return json.load(f)
    
    def validate(self, config: Dict[str, Any], schema_path: Path):
        """Validate configuration against schema."""
        if schema_path not in self.validators:
            schema = self.load_schema(schema_path)
            self.validators[schema_path] = Draft7Validator(schema)
        
        validator = self.validators[schema_path]
        errors = list(validator.iter_errors(config))
        
        if errors:
            error_messages = []
            for error in errors:
                path = ".".join(str(p) for p in error.path)
                message = error.message
                error_messages.append(f"{path}: {message}")
            
            raise jsonschema.ValidationError(
                f"Configuration validation failed:\n" + "\n".join(error_messages)
            )
    
    def is_valid(self, config: Dict[str, Any], schema_path: Path) -> bool:
        """Check if configuration is valid without raising exception."""
        try:
            self.validate(config, schema_path)
            return True
        except jsonschema.ValidationError:
            return False
    
    def get_schema_errors(self, config: Dict[str, Any], schema_path: Path) -> list:
        """Get list of validation errors without raising exception."""
        try:
            self.validate(config, schema_path)
            return []
        except jsonschema.ValidationError as e:
            return str(e).split("\n")[1:]  # Skip the first line