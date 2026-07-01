"""
TalentRank AI — Centralised Logging Setup
=========================================
Provides a consistent logger across all modules.
"""
import logging
import sys
from pathlib import Path
from typing import Optional
import yaml


def get_logger(name: str, config_path: str = "config/config.yaml") -> logging.Logger:
    """
    Create and return a configured logger for the given module name.

    Args:
        name: Logger name (typically __name__ of the calling module).
        config_path: Path to the YAML configuration file.

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Prevent duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    # Load config
    log_level = logging.INFO
    log_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    log_file: Optional[str] = None
    console_enabled = True

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        log_cfg = cfg.get("logging", {})
        log_level = getattr(logging, log_cfg.get("level", "INFO").upper(), logging.INFO)
        log_format = log_cfg.get("format", log_format)
        console_enabled = log_cfg.get("console", True)
        if log_cfg.get("file", False):
            log_file = cfg.get("paths", {}).get("log_file", "output/talentrank.log")
    except Exception:
        pass  # Use defaults if config not available

    logger.setLevel(log_level)
    formatter = logging.Formatter(log_format, datefmt="%Y-%m-%d %H:%M:%S")

    # Console handler
    if console_enabled:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler
    if log_file:
        try:
            Path(log_file).parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Could not set up file logging: {e}")

    return logger
