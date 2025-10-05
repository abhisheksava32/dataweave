"""Logging infrastructure for DataWeave."""

import logging
import sys


_configured = False


def setup_logging(level="INFO", log_file=None, fmt=None):
    global _configured
    if _configured:
        return

    if fmt is None:
        fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

    root_logger = logging.getLogger("dataweave")
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(fmt))
    root_logger.addHandler(console_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(fmt))
        root_logger.addHandler(file_handler)

    _configured = True


def get_logger(name):
    return logging.getLogger(f"dataweave.{name}")
