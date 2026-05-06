import json
import logging
import os

CONFIG_DIR = os.path.expanduser("~/.config/jules-cli")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
LOG_FILE = os.path.join(CONFIG_DIR, "debug.log")

def setup_logging():
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR, exist_ok=True)
    
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

def load_config():
    if not os.path.exists(CONFIG_FILE):
        return None
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Failed to load config: {str(e)}")
        return None

def save_config(api_key, default_source, access_token=None):
    config = {
        "api_key": api_key,
        "default_source": default_source
    }
    if access_token:
        config["access_token"] = access_token
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        logging.error(f"Failed to save config: {str(e)}")
        raise RuntimeError(f"Failed to save configuration: {str(e)}")
