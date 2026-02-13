"""
Logging configuration for LaunchVerse Evaluation Pipeline
"""
import logging
import sys
from datetime import datetime
from pathlib import Path


def setup_logger(name: str = "launchverse", level: int = logging.INFO) -> logging.Logger:
    """
    Setup and configure logger
    
    Args:
        name: Logger name
        level: Logging level
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger


def log_llm_call(logger: logging.Logger, agent_name: str, prompt: str, response: str):
    """
    Log LLM API calls for debugging and auditing
    
    Args:
        logger: Logger instance
        agent_name: Name of the agent making the call
        prompt: Prompt sent to LLM
        response: Response from LLM
    """
    logger.debug(f"=== LLM Call: {agent_name} ===")
    logger.debug(f"Prompt: {prompt[:200]}...")
    logger.debug(f"Response: {response[:200]}...")
    logger.debug("=" * 50)


# Create default logger
default_logger = setup_logger()
