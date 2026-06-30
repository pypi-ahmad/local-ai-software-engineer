from __future__ import annotations

import sys

from loguru import logger


def configure_logging() -> None:
    """Configure JSON structured logging for runtime and containers."""
    logger.remove()
    logger.add(sys.stdout, serialize=True, backtrace=False, diagnose=False)


__all__ = ["configure_logging", "logger"]
