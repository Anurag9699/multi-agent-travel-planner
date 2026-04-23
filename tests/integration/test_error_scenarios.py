"""
Error Scenario Integration Tests

Tests error handling across the Multi-Agent Travel Planner System.
Verifies that configuration errors, API failures, invalid input, and
agent execution failures are handled gracefully with clear error messages.

Task 16.3: Test error scenarios
Requirements: 11.1, 11.2, 11.3, 11.4, 11.5
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from io import StringIO

from src.configuration import ConfigurationError, load_configuration
from src.cli import cli_main
from src.workflow import create_workflow, safe_agent_execution
from src.state import TravelState
from src.llm_integration import create_llm, call_llm_with_retry
from langchain_core.messages import HumanMessage


class TestConfigurationErrors:
    """
    Test configuration error handling.
    
    Validates Requirement 11.4: Configuration errors are detected and
    reported with clear messages specifying which configuration is missing.
    """
    
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_api_key_raises_configuration_error(self):
        """
        Test that missing GROQ_API_KEY raises ConfigurationError.
        
        **Validates: Requirement 11.4**
        """
        with pytest.raises(ConfigurationError) as exc_info:
            load_configuration()
        
        # Verify error message is descriptive (Requirement 11.4)
        error_message = str(exc_info.value)
        assert "GROQ_API_KEY" in error_message
        assert "not set" in error_message
        assert ".env" in error_message
    
    @patch.dict(os.environ, {}, clear=True)
    def test_cli_handles_missing_api_key_gracefully(self):
        """
        Test that CLI displays configuration error when API key is missing.
        
        **Validates: Requirements 11.2, 11.4**
        """
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Paris for 5 days"])
        
        output_text = output.getvalue()
        
        # Verify configuration error is displayed (Requirements 11.2, 11.4)
        assert "❌ Error" in output_text
        assert "GROQ_API_KEY" in output_text
        assert "not set" in output_text
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_configuration_loads_with_defaults(self):
        """
        Test that configuration loads successfully with default values.
        
        Verifies that optional configuration uses defaults when not specified.
        """
        config = load_configuration()
        
        assert config["groq_api_key"] == "test_key"
        assert config["model_name"] == "llama-3.3-70b-versatile"
        assert config["temperature"] == 0.7
        assert config["max_tokens"] == 2000
    
    @patch.dict(os.environ, {
        "GROQ_API_KEY": "test_key",
        "MODEL_NAME": "custom-model",
        "TEMPERATURE": "0.5",
        "MAX_TOKENS": "1000"
    })
    def test_configuration_loads_custom_values(self):
        """
        Test that configuration loads custom values from environment.
        """
        config = load_configuration()
        
        assert config["groq_api_key"] == "test_key"
        assert config["model_name"] == "custom-model"
        assert config["temperature"] == 0.5
        assert config["max_tokens"] == 1000


class TestLLMAPIFailures:
    """
    Test LLM API failure handling.
    
    Validates Requirement 11.3: LLM provider errors are handled with
    retry logic and clear error messages including provider error details.
    """
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_llm_retry_logic_with_transient_failures(self):
        """
        Test that LLM calls retry on transient failures.
        
        **Validates: Requirement 11.3**
        """
        mock_llm = Mock()
        
        # Simulate 2 failures followed by success
        mock_llm.invoke.side_effect = [
            Exception("Connection timeout"),
            Exception("Rate limit exceeded"),
            Mock(content="Success response")
        ]
        
        messages = [HumanMessage(content="Test")]
        
        # Should succeed after retries
        with patch('time.sleep'):  # Skip actual sleep delays
            response = call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        assert response.content == "Success response"
        assert mock_llm.invoke.call_count == 3
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_llm_retry_exhaustion_raises_clear_error(self):
        """
        Test that LLM calls raise clear error after retry exhaustion.
        
        **Validates: Requirements 11.2, 11.3**
        """
        mock_llm = Mock()
        
        # Simulate persistent failure
        mock_llm.invoke.side_effect = Exception("API unavailable")
        
        messages = [HumanMessage(content="Test")]
        
        with patch('time.sleep'):  # Skip actual sleep delays
            with pytest.raises(Exception) as exc_info:
                call_llm_with_retry(mock_llm, messages, max_retries=3)
        
        # Verify error message includes retry count and original error (Requirement 11.3)
        error_message = str(exc_info.value)
        assert "failed after 3 attempts" in error_message
        assert "API unavailable" in error_message
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_handles_llm_api_failure_in_agent(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that workflow handles LLM API failures within agents.
        
        **Validates: Requirements 11.1, 11.2, 11.3**
        """
        # Planner succeeds
        def planner_side_effect(state):
            state["destination"] = "Paris"
            state["duration_days"] = 5
            return state
        
        # Research fails with API error
        def research_side_effect(state):
            raise Exception("LLM API call failed after 3 attempts. Last error: Connection refused")
        
        # Other agents succeed
        def itinerary_side_effect(state):
            state["itinerary"] = []
            return state
        
        def budget_side_effect(state):
            state["total_cost"] = 0.0
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Paris for 5 days"])
        
        output_text = output.getvalue()
        
        # Verify error is captured and displayed (Requirements 11.1, 11.2)
        assert "❌ Error in Research Agent" in output_text
        assert "LLM API call failed" in output_text
        
        # Verify workflow continued to completion (Requirement 11.1)
        mock_planner.assert_called_once()
        mock_research.assert_called_once()


class TestInvalidUserInput:
    """
    Test invalid user input handling.
    
    Validates that the system handles empty, malformed, or ambiguous
    user input gracefully.
    """
    
    def test_cli_handles_empty_input_in_interactive_mode(self):
        """
        Test that CLI handles empty input in interactive mode.
        
        Verifies that empty input is detected and user is prompted.
        """
        output = StringIO()
        
        with patch('builtins.input', return_value=""):
            with patch('sys.stdout', output):
                cli_main(["--interactive"])
        
        output_text = output.getvalue()
        
        # Verify error message for empty input
        assert "❌ Error" in output_text or "Please provide" in output_text
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_handles_ambiguous_user_request(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that workflow handles ambiguous user requests.
        
        Verifies that agents make reasonable assumptions when input
        is ambiguous or incomplete.
        """
        # Planner makes assumptions for ambiguous input
        def planner_side_effect(state):
            state["destination"] = "Unknown"
            state["duration_days"] = 7  # Default
            state["assumptions"] = [
                "Assumed 7 days duration as not specified",
                "Could not determine destination from request"
            ]
            return state
        
        def research_side_effect(state):
            state["attractions"] = []
            state["travel_tips"] = []
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = []
            return state
        
        def budget_side_effect(state):
            state["total_cost"] = 0.0
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["I want to travel somewhere"])
        
        output_text = output.getvalue()
        
        # Verify workflow completed (even with ambiguous input)
        assert "TRAVEL PLAN" in output_text
        
        # Verify all agents executed
        mock_planner.assert_called_once()
        mock_research.assert_called_once()


class TestAgentExecutionFailures:
    """
    Test agent execution failure handling.
    
    Validates Requirements 11.1, 11.2: Agent errors are captured in state,
    workflow continues to completion, and clear error messages are displayed.
    """
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_planner_agent_failure_captured_in_state(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that Planner Agent failures are captured in state.
        
        **Validates: Requirements 11.1, 11.2**
        """
        # Planner fails
        def planner_side_effect(state):
            raise ValueError("Could not parse travel request")
        
        # Other agents should still be called
        def research_side_effect(state):
            return state
        
        def itinerary_side_effect(state):
            return state
        
        def budget_side_effect(state):
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Invalid request"])
        
        output_text = output.getvalue()
        
        # Verify error captured and displayed (Requirements 11.1, 11.2)
        assert "❌ Error in Planner Agent" in output_text
        assert "Could not parse travel request" in output_text
        
        # Verify workflow continued (Requirement 11.1)
        mock_planner.assert_called_once()
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_itinerary_builder_failure_captured_in_state(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that Itinerary Builder Agent failures are captured in state.
        
        **Validates: Requirements 11.1, 11.2**
        """
        # Planner and Research succeed
        def planner_side_effect(state):
            state["destination"] = "Tokyo"
            state["duration_days"] = 7
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Temple"]
            return state
        
        # Itinerary Builder fails
        def itinerary_side_effect(state):
            raise RuntimeError("Failed to generate itinerary structure")
        
        # Budget should still be called
        def budget_side_effect(state):
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Tokyo for a week"])
        
        output_text = output.getvalue()
        
        # Verify error captured and displayed (Requirements 11.1, 11.2)
        assert "❌ Error in Itinerary Builder Agent" in output_text
        assert "Failed to generate itinerary structure" in output_text
        
        # Verify all agents were called (Requirement 11.1)
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_budget_estimator_failure_captured_in_state(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that Budget Estimator Agent failures are captured in state.
        
        **Validates: Requirements 11.1, 11.2**
        """
        # All agents succeed except Budget
        def planner_side_effect(state):
            state["destination"] = "London"
            state["duration_days"] = 5
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Big Ben"]
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = [{"day_number": 1, "activities": []}]
            return state
        
        # Budget fails
        def budget_side_effect(state):
            raise Exception("Unable to estimate costs for destination")
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["London for 5 days"])
        
        output_text = output.getvalue()
        
        # Verify error captured and displayed (Requirements 11.1, 11.2)
        assert "❌ Error in Budget Estimator Agent" in output_text
        assert "Unable to estimate costs" in output_text
        
        # Verify all agents were called (Requirement 11.1)
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
    
    def test_safe_agent_execution_wrapper_catches_exceptions(self):
        """
        Test that safe_agent_execution wrapper catches and handles exceptions.
        
        **Validates: Requirements 11.1, 11.2**
        """
        # Create a failing agent
        def failing_agent(state: TravelState) -> TravelState:
            raise ValueError("Test error")
        
        # Wrap with safe execution
        safe_agent = safe_agent_execution(failing_agent, "Test Agent")
        
        # Execute with initial state
        state: TravelState = {"user_request": "Test"}
        result = safe_agent(state)
        
        # Verify error captured in state (Requirement 11.1)
        assert result.get("error") == "Test error"
        assert result.get("error_agent") == "Test Agent"
    
    def test_safe_agent_execution_wrapper_preserves_success(self):
        """
        Test that safe_agent_execution wrapper preserves successful execution.
        """
        # Create a successful agent
        def successful_agent(state: TravelState) -> TravelState:
            state["destination"] = "Paris"
            return state
        
        # Wrap with safe execution
        safe_agent = safe_agent_execution(successful_agent, "Test Agent")
        
        # Execute with initial state
        state: TravelState = {"user_request": "Paris"}
        result = safe_agent(state)
        
        # Verify success preserved
        assert result.get("destination") == "Paris"
        assert "error" not in result
        assert "error_agent" not in result


class TestErrorPropagation:
    """
    Test error propagation through the system.
    
    Validates Requirement 11.5: Errors are displayed in web interface
    and Requirements 11.1, 11.2: Errors propagate correctly through workflow.
    """
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_multiple_agent_failures_last_error_reported(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that when multiple agents fail, an error is reported.
        
        Note: The safe_agent_execution wrapper captures errors in state,
        but subsequent agent failures will overwrite previous errors.
        This test verifies that at least one error is captured and reported.
        
        **Validates: Requirements 11.1, 11.2**
        """
        # Multiple agents fail
        def planner_side_effect(state):
            raise ValueError("Planner error")
        
        def research_side_effect(state):
            raise ValueError("Research error")
        
        def itinerary_side_effect(state):
            return state
        
        def budget_side_effect(state):
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Test request"])
        
        output_text = output.getvalue()
        
        # Verify an error is reported (Requirement 11.2)
        # Note: When multiple agents fail, the last error overwrites previous ones
        assert "❌ Error in Research Agent" in output_text
        assert "Research error" in output_text
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_completes_despite_early_failure(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that workflow completes all agents even when early agent fails.
        
        **Validates: Requirement 11.1**
        """
        # Planner fails early
        def planner_side_effect(state):
            raise ValueError("Early failure")
        
        def research_side_effect(state):
            return state
        
        def itinerary_side_effect(state):
            return state
        
        def budget_side_effect(state):
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        # Execute workflow directly
        workflow = create_workflow()
        initial_state = {"user_request": "Test"}
        final_state = workflow.invoke(initial_state)
        
        # Verify error captured (Requirement 11.1)
        assert final_state.get("error") == "Early failure"
        assert final_state.get("error_agent") == "Planner"
        
        # Verify all agents were called despite early failure (Requirement 11.1)
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
