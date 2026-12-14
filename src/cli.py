""" Command - line entry point for the market-data-pipline"""

import logging
import pandas as pd
import pathlib
import argparse

from src.clean import clean_prices
from logging.handlers import RotatingFileHandler
from pathlib import Path
from src.config import load_config


logger = logging.getLogger(__name__)

def setup_logging(level:str) -> None:
        config = load_config(args.config)
        formatter = logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s: %(message)s"
    )

        # ,1Root logger acts as the main gate keeper
        # Set it to DEBUG so nothing gets blocked brefore reaching the handler

        root = logging.getLogger()
        root.setLevel(logging.DEBUG)

        # 2. Console handler gets user specified level

        console = logging.StreamHandler()
        console.setLevel(level.upper())
        console.setFormatter(formatter)
        root.addHandler(console)

        # File handler gets everything (DEBUG) for troubleshooting later
        p = pathlib.Path("logs/pipeline.log")
        p.parent.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler("logs/pipeline.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8")

        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        root.addHandler(file_handler)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Market data pipline")

    parser.add_argument(
        "--config",
        default="config.toml",
        help="Path to config (default: config.toml)",
    )

    parser.add_argument(
        "--log-level",
        default="INFO",
        type=str.upper,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Console log level (default: INFO)",
    )

    return parser.parse_args()

    
def main() -> None:
    args = parse_args()
    setup_logging(args.log_level)
    logger.info("Pipeline Starting (using config: %s)", args.config)

    # Later: load config, fetch -> validate -> clean -> store
    # For now, a quick test using the sample file:
    
    config = load_config(args.config)
    tickers = config["data"]["tickers"]
    logger.info("Loaded %d tickers from %s", len(tickers), args.config)

    logger.info("Pipeline finished")

if __name__ == "__main__":
    main()