"""
Tests for Config Loader Module
"""

import pytest
import tempfile
import os
from pathlib import Path
from src.config_loader import ConfigLoader, ConfigManager


class TestConfigLoader:
    """Test cases for ConfigLoader class."""
    
    def test_load_yaml_config(self):
        """Test loading YAML configuration file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
app:
  name: "Test App"
  version: "1.0.0"
server:
  port: 8080
""")
            temp_path = f.name
        
        try:
            loader = ConfigLoader(temp_path)
            config = loader.load(validate=False)
            
            assert config['app']['name'] == "Test App"
            assert config['app']['version'] == "1.0.0"
            assert config['server']['port'] == 8080
        finally:
            os.unlink(temp_path)
    
    def test_load_nonexistent_file(self):
        """Test loading non-existent file raises FileNotFoundError."""
        loader = ConfigLoader("/nonexistent/path/config.yaml")
        with pytest.raises(FileNotFoundError):
            loader.load()
    
    def test_unsupported_format(self):
        """Test loading unsupported file format raises ValueError."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("some text")
            temp_path = f.name
        
        try:
            loader = ConfigLoader(temp_path)
            with pytest.raises(ValueError):
                loader.load()
        finally:
            os.unlink(temp_path)
    
    def test_env_var_replacement(self):
        """Test environment variable replacement in configuration."""
        os.environ['TEST_DB_HOST'] = 'test-host'
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
database:
  host: "${TEST_DB_HOST:localhost}"
  port: "${TEST_DB_PORT:5432}"
""")
            temp_path = f.name
        
        try:
            loader = ConfigLoader(temp_path)
            config = loader.load(validate=False)
            
            assert config['database']['host'] == 'test-host'
            assert config['database']['port'] == '5432'  # Default value
        finally:
            os.unlink(temp_path)
            del os.environ['TEST_DB_HOST']
    
    def test_config_caching(self):
        """Test that configuration is cached."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("key: value")
            temp_path = f.name
        
        try:
            loader = ConfigLoader(temp_path)
            config1 = loader.load(validate=False)
            config2 = loader.load(validate=False)
            
            # Both should be the same object due to caching
            assert config1 is config2
        finally:
            os.unlink(temp_path)
    
    def test_reload_clears_cache(self):
        """Test that reload clears the cache."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("key: original")
            temp_path = f.name
        
        try:
            loader = ConfigLoader(temp_path)
            config1 = loader.load(validate=False)
            
            # Modify the file
            with open(temp_path, 'w') as f:
                f.write("key: modified")
            
            config2 = loader.reload()
            
            assert config1['key'] == 'original'
            assert config2['key'] == 'modified'
        finally:
            os.unlink(temp_path)


class TestConfigManager:
    """Test cases for ConfigManager class."""
    
    def test_add_and_get_config(self):
        """Test adding and retrieving configurations."""
        manager = ConfigManager()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("app:\n  name: 'Test'")
            temp_path = f.name
        
        try:
            manager.add_config('app', temp_path)
            config = manager.get_config('app')
            
            assert config['app']['name'] == 'Test'
        finally:
            os.unlink(temp_path)
    
    def test_get_nonexistent_config(self):
        """Test getting non-existent config raises KeyError."""
        manager = ConfigManager()
        with pytest.raises(KeyError):
            manager.get_config('nonexistent')
    
    def test_reload_all(self):
        """Test reloading all configurations."""
        manager = ConfigManager()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f1:
            f1.write("value: 1")
            temp_path1 = f1.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f2:
            f2.write("value: 2")
            temp_path2 = f2.name
        
        try:
            manager.add_config('config1', temp_path1)
            manager.add_config('config2', temp_path2)
            
            # Load both configs
            config1_orig = manager.get_config('config1')
            config2_orig = manager.get_config('config2')
            
            # Modify files
            with open(temp_path1, 'w') as f:
                f.write("value: 10")
            with open(temp_path2, 'w') as f:
                f.write("value: 20")
            
            # Reload all
            manager.reload_all()
            
            config1_new = manager.get_config('config1')
            config2_new = manager.get_config('config2')
            
            assert config1_orig['value'] == 1
            assert config2_orig['value'] == 2
            assert config1_new['value'] == 10
            assert config2_new['value'] == 20
        finally:
            os.unlink(temp_path1)
            os.unlink(temp_path2)