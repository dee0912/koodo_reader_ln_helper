"""
Configuration management for Koodo Reader Link Tool.

Handles loading and saving configuration settings.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any


class Config:
    """Configuration manager for the Koodo Reader Link Tool."""
    
    DEFAULT_CONFIG = {
        "book_directory": "~/Book/",
        "koodo_library_directory": "~/Book/书库/book/",
        "supported_formats": ["pdf", "epub", "mobi", "azw3"],
        "md5_mapping_file": "~/Book/tool/md5_mapping.json",
        "log_directory": "~/Book/tool/log/",
        "tool_directory": "~/Book/tool/"
    }
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config = self._load_config()
        self._ensure_directories()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        tool_dir = Path(self.DEFAULT_CONFIG["tool_directory"]).expanduser()
        return str(tool_dir / "config.json")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        config_path = Path(self.config_path).expanduser()
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                # Merge with defaults to ensure all keys exist
                config = self.DEFAULT_CONFIG.copy()
                config.update(loaded_config)
                return config
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load config from {config_path}: {e}")
                print("Using default configuration")
        
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """Save current configuration to file."""
        config_path = Path(self.config_path).expanduser()
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise Exception(f"Could not save config to {config_path}: {e}")
    
    def _ensure_directories(self):
        """Ensure all required directories exist."""
        directories = [
            self.get_tool_directory(),
            self.get_log_directory(),
            Path(self.get_md5_mapping_file()).parent
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_book_directory(self) -> Path:
        """Get the book directory path."""
        return Path(self.config["book_directory"]).expanduser()
    
    def get_koodo_library_directory(self) -> Path:
        """Get the Koodo library directory path."""
        return Path(self.config["koodo_library_directory"]).expanduser()
    
    def get_supported_formats(self) -> List[str]:
        """Get the list of supported file formats."""
        return self.config["supported_formats"]
    
    def get_md5_mapping_file(self) -> Path:
        """Get the MD5 mapping file path."""
        return Path(self.config["md5_mapping_file"]).expanduser()
    
    def get_log_directory(self) -> Path:
        """Get the log directory path."""
        return Path(self.config["log_directory"]).expanduser()
    
    def get_tool_directory(self) -> Path:
        """Get the tool directory path."""
        return Path(self.config["tool_directory"]).expanduser()
    
    def is_koodo_library_in_book_directory(self) -> bool:
        """Check if Koodo library directory is inside book directory."""
        try:
            book_dir = self.get_book_directory().resolve()
            koodo_dir = self.get_koodo_library_directory().resolve()
            return str(koodo_dir).startswith(str(book_dir))
        except (OSError, ValueError):
            return False
    
    def update_config(self, key: str, value: Any):
        """Update a configuration value."""
        self.config[key] = value
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self.config.get(key, default)
