"""
Unit tests for the LLM integration module.

Tests the create_llm() and call_llm_with_retry() functions with various
scenarios including successful calls, retries, and error handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq

from src.llm_integration import create_llm, call_llm_with_retry
from src.configuration import ConfigurationError


class TestCreateLLM:
    """Tests for the create_llm() function."""
    
    def test_create_llm_with_config(self):
        """Test creating LLM with provided configuration."""
        config = {
            "groq_api_key": "test-api-key",
            "model_name": "llama-3.3-70b-versatile",
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        llm = create_llm(config)
        
        assert isinstance(llm, ChatGroq)
        # API key is wrapped in SecretStr for security
        assert str(llm.groq_api_key) == "**********"
        assert llm.model_name == "llama-3.3-70b-versatile"
        assert llm.temperature == 0.7
        assert llm.max_tokens == 2000
    
    @patch('src.llm_integration.load_configuration')
    def test_create_llm_without_config(self, mock_load_config):
        """Test creating LLM without config loads configuration automatically."""
        mock_load_config.return_value = {
            "groq_api_key": "auto-loaded-key",
            "model_name": "llama-3.3-70b-versatile",
            "temperature": 0.5,
            "max_tokens": 1500
        }
        
        llm = create_llm()
        
        mock_load_config.assert_called_once()
        assert isinstance(llm, ChatGroq)
        # Verify configuration was applied (API key is masked)
        assert llm.model_name == "llama-3.3-70b-versatile"
        assert llm.temperature == 0.5
        assert llm.max_tokens == 1500
    
    @patch('src.llm_integration.load_configuration')
    def test_create_llm_propagates_configuration_error(self, mock_load_config):
        """Test that configuration errors are propagated."""
        mock_load_config.side_effect = ConfigurationError("Missing API key")
        
        with pytest.raises(ConfigurationError, match="Missing API key"):
            create_llm()
    
    def test_create_llm_with_custom_model(self):
        """Test creating LLM with custom model name."""
        config = {
            "groq_api_key": "test-key",
            "model_name": "custom-model",
            "temperature": 0.9,
            "max_tokens": 3000
        }
        
        llm = create_llm(config)
        
        assert llm.model_name == "custom-model"
        assert llm.temperature == 0.9
        assert llm.max_tokens == 3000


class TestCallLLMWithRetry:
    """Tests for the call_llm_with_retry() function."""
    
    def test_successful_call_first_attempt(self):
        """Test successful LLM call on first attempt."""
        mock_llm = Mock(spec=ChatGroq)
        mock_response = AIMessage(content="Paris is the capital of France")
        mock_llm.invoke.return_value = mock_response
        
        messages = [HumanMessage(content="What is the capital of France?")]
        response = call_llm_with_retry(mock_llm, messages)
        
        assert response == mock_response
        assert mock_llm.invoke.call_count == 1
    
    @patch('src.llm_integration.time.sleep')
    def test_retry_on_failure_then_success(self, mock_sleep):
        """Test retry logic when first attempt fails but second succeeds."""
        mock_llm = Mock(spec=ChatGroq)
        mock_response = AIMessage(content="Success")
        
        # First call fails, second succeeds
        mock_llm.invoke.side_effect = [
            Exception("Connection error"),
            mock_response
        ]
        
        messages = [HumanMessage(content="Test")]
        response = call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        assert response == mock_response
        assert mock_llm.invoke.call_count == 2
        # Should have slept once (2^0 = 1 second)
        mock_sleep.assert_called_once_with(1)
    
    @patch('src.llm_integration.time.sleep')
    def test_exponential_backoff(self, mock_sleep):
        """Test exponential backoff timing."""
        mock_llm = Mock(spec=ChatGroq)
        mock_response = AIMessage(content="Success")
        
        # Fail twice, succeed on third attempt
        mock_llm.invoke.side_effect = [
            Exception("Error 1"),
            Exception("Error 2"),
            mock_response
        ]
        
        messages = [HumanMessage(content="Test")]
        response = call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        assert response == mock_response
        assert mock_llm.invoke.call_count == 3
        # Should have slept twice: 2^0=1 second, then 2^1=2 seconds
        assert mock_sleep.call_count == 2
        mock_sleep.assert_any_call(1)
        mock_sleep.assert_any_call(2)
    
    @patch('src.llm_integration.time.sleep')
    def test_all_retries_fail(self, mock_sleep):
        """Test that exception is raised when all retries fail."""
        mock_llm = Mock(spec=ChatGroq)
        mock_llm.invoke.side_effect = Exception("Persistent connection error")
        
        messages = [HumanMessage(content="Test")]
        
        with pytest.raises(Exception) as exc_info:
            call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        assert "failed after 3 attempts" in str(exc_info.value)
        assert "Persistent connection error" in str(exc_info.value)
        assert mock_llm.invoke.call_count == 3
    
    @patch('src.llm_integration.time.sleep')
    def test_custom_max_retries(self, mock_sleep):
        """Test custom max_retries parameter."""
        mock_llm = Mock(spec=ChatGroq)
        mock_llm.invoke.side_effect = Exception("Error")
        
        messages = [HumanMessage(content="Test")]
        
        with pytest.raises(Exception) as exc_info:
            call_llm_with_retry(mock_llm, messages, max_retries=5)
        
        assert "failed after 5 attempts" in str(exc_info.value)
        assert mock_llm.invoke.call_count == 5
    
    def test_empty_messages_list(self):
        """Test handling of empty messages list."""
        mock_llm = Mock(spec=ChatGroq)
        mock_response = AIMessage(content="Empty response")
        mock_llm.invoke.return_value = mock_response
        
        messages = []
        response = call_llm_with_retry(mock_llm, messages)
        
        assert response == mock_response
        mock_llm.invoke.assert_called_once_with([])
    
    @patch('src.llm_integration.time.sleep')
    def test_different_exception_types(self, mock_sleep):
        """Test retry works with different exception types."""
        mock_llm = Mock(spec=ChatGroq)
        mock_response = AIMessage(content="Success")
        
        # Different exception types
        mock_llm.invoke.side_effect = [
            ConnectionError("Network error"),
            TimeoutError("Request timeout"),
            mock_response
        ]
        
        messages = [HumanMessage(content="Test")]
        response = call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        assert response == mock_response
        assert mock_llm.invoke.call_count == 3


class TestIntegration:
    """Integration tests combining create_llm and call_llm_with_retry."""
    
    @patch('src.llm_integration.load_configuration')
    @patch('src.llm_integration.ChatGroq')
    def test_end_to_end_workflow(self, mock_chatgroq_class, mock_load_config):
        """Test complete workflow from config to LLM call."""
        mock_load_config.return_value = {
            "groq_api_key": "test-key",
            "model_name": "llama-3.3-70b-versatile",
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        # Create mock LLM instance
        mock_llm_instance = Mock()
        mock_response = AIMessage(content="Test response")
        mock_llm_instance.invoke.return_value = mock_response
        mock_chatgroq_class.return_value = mock_llm_instance
        
        # Create LLM
        llm = create_llm()
        
        # Verify ChatGroq was instantiated with correct config
        mock_chatgroq_class.assert_called_once_with(
            groq_api_key="test-key",
            model_name="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=2000
        )
        
        # Call with retry
        messages = [HumanMessage(content="Test")]
        response = call_llm_with_retry(llm, messages)
        
        assert response == mock_response
        mock_llm_instance.invoke.assert_called_once_with(messages)
