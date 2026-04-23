"""
Configuration management for the Multi-Agent Travel Planner System.

This module handles loading and validating environment variables required
for the system to function, including API credentials and model configuration.
"""

import os
from dotenv import load_dotenv


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


def load_configuration():
    """
    Loads configuration from environment variables.
    
    Loads environment variables from a .env file (if present) and validates
    that all required configuration is present. Returns a dictionary with
    configuration values, using defaults for optional settings.
    
    Returns:
        dict: Configuration dictionary with keys:
            - groq_api_key (str): Groq API authentication key
            - model_name (str): LLM model identifier
            - temperature (float): LLM temperature setting
            - max_tokens (int): Maximum tokens per response
    
    Raises:
        ConfigurationError: If GROQ_API_KEY is not set in environment
    
    Example:
        >>> config = load_configuration()
        >>> llm = create_llm(config)
    """
    # Load environment variables from .env file
    load_dotenv()
    
    # Validate required configuration
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ConfigurationError(
            "GROQ_API_KEY environment variable is not set. "
            "Please set it in your .env file or environment."
        )
    
    # Build configuration dictionary with defaults for optional values
    config = {
        "groq_api_key": api_key,
        "model_name": os.getenv("MODEL_NAME", "llama-3.3-70b-versatile"),
        "temperature": float(os.getenv("TEMPERATURE", "0.7")),
        "max_tokens": int(os.getenv("MAX_TOKENS", "2000"))
    }
    
    return config
