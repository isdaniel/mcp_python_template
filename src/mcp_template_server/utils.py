"""
Utility functions for the MCP Template Server.

This module contains helper functions and utilities that can be shared
across different tool handlers and server components.
"""

import logging


logger = logging.getLogger("mcp-template")


def setup_logging(level: str = "INFO", debug: bool = False) -> None:
    """
    Set up logging configuration for the MCP server.
    
    Args:
        level: Log level as string (DEBUG, INFO, WARNING, ERROR)
        debug: If True, enables debug mode with more verbose logging
    """
    log_level = getattr(logging, level.upper(), logging.INFO)
    if debug:
        log_level = logging.DEBUG
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Set specific loggers
    logging.getLogger("mcp-template").setLevel(log_level)
    
    if debug:
        logging.getLogger("httpx").setLevel(logging.DEBUG)
        logging.getLogger("uvicorn").setLevel(logging.DEBUG)
    else:
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("uvicorn").setLevel(logging.INFO)


