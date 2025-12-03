"""
Tests for Schema Validator Module
"""

import pytest
import tempfile
import json
import yaml
from pathlib import Path
from src.validators.schema_validator import SchemaValidator


class TestSchemaValidator:
    """Test cases for SchemaValidator class."""
    
    def test_validate_valid_config(self):
        """Test validating a valid configuration."""
        validator = SchemaValidator()
        
        # Create schema file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            schema = {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer", "minimum": 0}
                },
                "required": ["name"]
            }
            json.dump(schema, f)
            schema_path = f.name
        
        # Create config file
        config = {
            "name": "John",
            "age": 30
        }
        
        try:
            # This should not raise an exception
            validator.validate(config, Path(schema_path))
            
            # Also test is_valid method
            assert validator.is_valid(config, Path(schema_path)) == True
            assert validator.get_schema_errors(config, Path(schema_path)) == []
        finally:
            Path(schema_path).unlink()
    
    def test_validate_invalid_config(self):
        """Test validating an invalid configuration."""
        validator = SchemaValidator()
        
        # Create schema file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            schema = {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer", "minimum": 0}
                },
                "required": ["name"]
            }
            yaml.dump(schema, f)
            schema_path = f.name
        
        # Create invalid config (age is string instead of integer)
        config = {
            "name": "John",
            "age": "thirty"  # Invalid: should be integer
        }
        
        try:
            # This should raise ValidationError
            with pytest.raises(Exception) as exc_info:
                validator.validate(config, Path(schema_path))
            
            assert "Configuration validation failed" in str(exc_info.value)
            
            # Test is_valid returns False
            assert validator.is_valid(config, Path(schema_path)) == False
            
            # Test get_schema_errors returns error messages
            errors = validator.get_schema_errors(config, Path(schema_path))
            assert len(errors) > 0
            assert "age" in errors[0]
        finally:
            Path(schema_path).unlink()
    
    def test_validate_missing_required_field(self):
        """Test validating config with missing required field."""
        validator = SchemaValidator()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            schema = {
                "type": "object",
                "properties": {
                    "name": {"type": "string"}
                },
                "required": ["name"]
            }
            json.dump(schema, f)
            schema_path = f.name
        
        config = {}  # Missing required 'name' field
        
        try:
            with pytest.raises(Exception) as exc_info:
                validator.validate(config, Path(schema_path))
            
            assert "Configuration validation failed" in str(exc_info.value)
            assert "name" in str(exc_info.value)
        finally:
            Path(schema_path).unlink()
    
    def test_yaml_schema_loading(self):
        """Test loading schema from YAML file."""
        validator = SchemaValidator()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump({
                "type": "object",
                "properties": {
                    "title": {"type": "string"}
                }
            }, f)
            schema_path = f.name
        
        config = {"title": "Test"}
        
        try:
            # This should work with YAML schema
            validator.validate(config, Path(schema_path))
            assert validator.is_valid(config, Path(schema_path)) == True
        finally:
            Path(schema_path).unlink()
    
    def test_schema_caching(self):
        """Test that schemas are cached for performance."""
        validator = SchemaValidator()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            schema = {"type": "object"}
            json.dump(schema, f)
            schema_path = Path(f.name)
        
        try:
            # First validation should load schema
            validator.validate({}, schema_path)
            
            # Modify the schema file (cache should prevent reload)
            with open(schema_path, 'w') as f:
                json.dump({"type": "array"}, f)  # Different schema!
            
            # Second validation should use cached schema
            # This should still succeed because it's using cached object schema
            validator.validate({}, schema_path)
            
            # But if we create a new validator, it should load the new schema
            new_validator = SchemaValidator()
            with pytest.raises(Exception):
                new_validator.validate({}, schema_path)  # Should fail with array schema
        finally:
            schema_path.unlink()