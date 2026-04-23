"""
LLM Integration module for the Multi-Agent Travel Planner System.

This module provides LLM creation and retry logic for interacting with
the Groq API through LangChain. It handles connection errors and implements
exponential backoff for failed API calls.
"""

import time
from typing import Any, List
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage

from configuration import load_configuration


def create_llm(config: dict = None) -> ChatGroq:
    """
    Creates a configured ChatGroq LLM instance.
    
    Initializes a LangChain ChatGroq instance with configuration from
    environment variables. If no config is provided, loads configuration
    automatically.
    
    Args:
        config: Optional configuration dictionary with keys:
            - groq_api_key (str): Groq API authentication key
            - model_name (str): LLM model identifier
            - temperature (float): LLM temperature setting
            - max_tokens (int): Maximum tokens per response
            If None, loads configuration using load_configuration()
    
    Returns:
        ChatGroq: Configured LLM instance ready for use
    
    Raises:
        ConfigurationError: If configuration is invalid or missing
    
    Example:
        >>> llm = create_llm()
        >>> response = llm.invoke([HumanMessage(content="Hello")])
    
    **Validates: Requirements 7.1, 7.2**
    """
    if config is None:
        config = load_configuration()
    
    return ChatGroq(
        groq_api_key=config["groq_api_key"],
        model_name=config["model_name"],
        temperature=config["temperature"],
        max_tokens=config["max_tokens"]
    )


def call_llm_with_retry(
    llm: ChatGroq,
    messages: List[BaseMessage],
    max_retries: int = 3
) -> Any:
    """
    Calls LLM with exponential backoff retry logic.
    
    Attempts to invoke the LLM with the provided messages, retrying on
    failure with exponential backoff. This handles transient API errors
    and connection issues gracefully.
    
    Args:
        llm: ChatGroq instance to use for the call
        messages: List of LangChain message objects (HumanMessage, SystemMessage, etc.)
        max_retries: Maximum number of retry attempts (default: 3)
    
    Returns:
        LLM response object from successful invocation
    
    Raises:
        Exception: If all retry attempts fail, raises exception with details
            about the failure and number of attempts made
    
    Retry Strategy:
        - Attempt 1: Immediate
        - Attempt 2: Wait 2^0 = 1 second
        - Attempt 3: Wait 2^1 = 2 seconds
        - Attempt N: Wait 2^(N-2) seconds
    
    Example:
        >>> llm = create_llm()
        >>> messages = [HumanMessage(content="What is the capital of France?")]
        >>> response = call_llm_with_retry(llm, messages, max_retries=3)
        >>> print(response.content)
    
    **Validates: Requirements 7.4, 7.5, 7.6**
    """
    last_error = None
    
    for attempt in range(max_retries):
        try:
            response = llm.invoke(messages)
            return response
        except Exception as e:
            last_error = e
            
            # If this was the last attempt, raise the error
            if attempt == max_retries - 1:
                raise Exception(
                    f"LLM API call failed after {max_retries} attempts. "
                    f"Last error: {str(e)}"
                ) from e
            
            # Exponential backoff: wait 2^attempt seconds
            wait_time = 2 ** attempt
            time.sleep(wait_time)
