"""
YAML Parser Module
Handles parsing of YAML configuration files.
"""

import yaml
from pathlib import Path
from typing import Any, Dict


class YamlParser:
    """Parser for YAML configuration files."""
    
    def __init__(self):
        self.safe_loader = yaml.SafeLoader
    
    def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse YAML file and return configuration dictionary."""
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                return yaml.load(f, Loader=self.safe_loader)
            except yaml.YAMLError as e:
                raise ValueError(f"Invalid YAML in {file_path}: {e}")
    
    def parse_string(self, yaml_string: str) -> Dict[str, Any]:
        """Parse YAML from string."""
        try:
            return yaml.load(yaml_string, Loader=self.safe_loader)
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML string: {e}")
    
    def dump(self, config: Dict[str, Any], file_path: Path):
        """Dump configuration to YAML file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)