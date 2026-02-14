"""
Configuration handler for iProject Agent
"""
import json
import os
from pathlib import Path


class Config:
    def __init__(self, config_file="agent_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from JSON file"""
        # Look for config in same directory as script
        config_path = Path(__file__).parent.parent / self.config_file
        
        if not config_path.exists():
            # Create default config
            default_config = {
                "server_url": "wss://localhost:8001",
                "machine_name": os.environ.get("COMPUTERNAME", "UNKNOWN"),
                "screenshot_interval": 5,
                "reconnect_attempts": 10,
                "reconnect_delay": 5,
                "compression_quality": 60,
                "enable_student_login": False
            }
            self.save_config(default_config)
            return default_config
        
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def save_config(self, config):
        """Save configuration to JSON file"""
        config_path = Path(__file__).parent.parent / self.config_file
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    
    def get(self, key, default=None):
        """Get a configuration value"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Set a configuration value"""
        self.config[key] = value
        self.save_config(self.config)


# Global config instance
config = Config()
