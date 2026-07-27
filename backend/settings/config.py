import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_PATH = os.path.join(BASE_DIR, 'config.json')

DEFAULT_CONFIG = {
    'capture_interval': 1.0,           # in seconds
    'confidence_threshold': 50.0,      # percent (0.0 to 100.0)
    'enable_notifications': True,
    'gpu_mode': False,
    'screenshot_retention_days': 7,
    'dark_mode': True
}

def load_config():
    """
    Loads config from config.json, or creates it with defaults if missing.
    """
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_PATH, 'r') as f:
            config = json.load(f)
        # Verify keys are present
        updated = False
        for k, v in DEFAULT_CONFIG.items():
            if k not in config:
                config[k] = v
                updated = True
        if updated:
            save_config(config)
        return config
    except Exception as e:
        print(f"Error loading configuration: {e}. Reverting to defaults.")
        return DEFAULT_CONFIG.copy()

def save_config(config_dict):
    """
    Saves configuration dict to config.json.
    """
    try:
        with open(CONFIG_PATH, 'w') as f:
            json.dump(config_dict, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False
