import tomllib
import pathlib
from pathlib import Path
import logging
from typing import Any

logger = logging.getLogger(__name__)

def load_config(path: str) -> dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        logger.error("Config file not found", config_path())
        raise FileNotFoundError(f"Missing config file:", (config_path))
    
    with open(path, "rb") as f:
        config =tomllib.load(f)

    logger.debug("Loaded config from %s", config_path)
    return config






