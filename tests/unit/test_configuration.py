"""
Unit tests for the configuration module.

Tests configuration loading, validation, and error handling.
"""

import os
import pytest
from unittest.mock import patch
from src.configuration import ConfigurationError, load_configuration


class TestConfigurationError:
    """Tests for ConfigurationError exception class."""
    
    def test_configuration_error_is_exception(self):
        """ConfigurationError should be an Exception subclass."""
        error = ConfigurationError("test error")
        assert isinstance(error, Exception)
    
    def test_configuration_error_message(self):
        """ConfigurationError should preserve error message."""
        message = "API key is missing"
        error = ConfigurationError(message)
        assert str(error) == message


class TestLoadConfiguration:
    """Tests for load_configuration function."""
    
    def test_load_configuration_with_api_key(self):
        """Should return config dict when GROQ_API_KEY is set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_api_key_123"
        }, clear=True):
            config = load_configuration()
            
            assert config["groq_api_key"] == "test_api_key_123"
            assert "model_name" in config
            assert "temperature" in config
            assert "max_tokens" in config
    
    def test_load_configuration_missing_api_key(self):
        """Should raise ConfigurationError when GROQ_API_KEY is missing."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ConfigurationError) as exc_info:
                load_configuration()
            
            error_message = str(exc_info.value)
            assert "GROQ_API_KEY" in error_message
            assert "not set" in error_message
            assert ".env" in error_message
    
    def test_load_configuration_default_model_name(self):
        """Should use default model name when MODEL_NAME not set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key"
        }, clear=True):
            config = load_configuration()
            
            assert config["model_name"] == "llama-3.3-70b-versatile"
    
    def test_load_configuration_custom_model_name(self):
        """Should use custom model name when MODEL_NAME is set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key",
            "MODEL_NAME": "custom-model"
        }, clear=True):
            config = load_configuration()
            
            assert config["model_name"] == "custom-model"
    
    def test_load_configuration_default_temperature(self):
        """Should use default temperature when TEMPERATURE not set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key"
        }, clear=True):
            config = load_configuration()
            
            assert config["temperature"] == 0.7
            assert isinstance(config["temperature"], float)
    
    def test_load_configuration_custom_temperature(self):
        """Should use custom temperature when TEMPERATURE is set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key",
            "TEMPERATURE": "0.9"
        }, clear=True):
            config = load_configuration()
            
            assert config["temperature"] == 0.9
            assert isinstance(config["temperature"], float)
    
    def test_load_configuration_default_max_tokens(self):
        """Should use default max_tokens when MAX_TOKENS not set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key"
        }, clear=True):
            config = load_configuration()
            
            assert config["max_tokens"] == 2000
            assert isinstance(config["max_tokens"], int)
    
    def test_load_configuration_custom_max_tokens(self):
        """Should use custom max_tokens when MAX_TOKENS is set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "test_key",
            "MAX_TOKENS": "4000"
        }, clear=True):
            config = load_configuration()
            
            assert config["max_tokens"] == 4000
            assert isinstance(config["max_tokens"], int)
    
    def test_load_configuration_all_custom_values(self):
        """Should use all custom values when all env vars are set."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "my_api_key",
            "MODEL_NAME": "my-model",
            "TEMPERATURE": "0.5",
            "MAX_TOKENS": "3000"
        }, clear=True):
            config = load_configuration()
            
            assert config["groq_api_key"] == "my_api_key"
            assert config["model_name"] == "my-model"
            assert config["temperature"] == 0.5
            assert config["max_tokens"] == 3000
    
    def test_load_configuration_empty_api_key(self):
        """Should raise ConfigurationError when GROQ_API_KEY is empty string."""
        with patch.dict(os.environ, {
            "GROQ_API_KEY": ""
        }, clear=True):
            with pytest.raises(ConfigurationError) as exc_info:
                load_configuration()
            
            assert "GROQ_API_KEY" in str(exc_info.value)
