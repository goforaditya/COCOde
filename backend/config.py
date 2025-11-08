"""Configuration management for Refabtor Local."""
import json
import os
from pathlib import Path
from typing import Optional


class Config:
    """Manages application configuration."""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.data = self._load_config()
    
    def _load_config(self) -> dict:
        """Load configuration from JSON file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self._default_config()
        return self._default_config()
    
    def _default_config(self) -> dict:
        """Return default configuration."""
        return {
            "api_base": os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
            "api_key": os.getenv("OPENAI_API_KEY", ""),
            "model": "gpt-4",
            "embedding_model": "text-embedding-3-small",
            "temperature": 0.7,
            "max_tokens": 2000,
            "top_p": 1.0,
            "chunk_size": 500,
            "chunk_overlap": 50,
            "max_context_chunks": 5
        }
    
    def save(self):
        """Save configuration to JSON file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default=None):
        """Get configuration value."""
        return self.data.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value."""
        self.data[key] = value
        self.save()
    
    def update(self, updates: dict):
        """Update multiple configuration values."""
        self.data.update(updates)
        self.save()


# Global configuration instance
config = Config()
