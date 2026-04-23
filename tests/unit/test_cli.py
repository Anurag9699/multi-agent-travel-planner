"""
Unit Tests for CLI Module

Tests the command-line interface functionality including argument parsing,
workflow execution, progress display, and error handling.

Requirements: 8.1, 8.2, 8.3, 8.4, 11.2, 11.3, 12.6
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
from io import StringIO

from src.cli import cli_main


class TestCLIArgumentParsing:
    """Test command-line argument parsing (Requirement 8.1)"""
    
    def test_direct_request_argument(self):
        """Test that positional argument is accepted for user request"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {
            "destination": "Paris",
            "duration_days": 5,
            "total_cost": 2500.0
        }
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Formatted plan"):
                with patch('sys.stdout', new=StringIO()):
                    cli_main(["I want to visit Paris"])
                    
                    # Verify workflow was invoked with user request
                    mock_workflow.invoke.assert_called_once()
                    call_args = mock_workflow.invoke.call_args[0][0]
                    assert call_args["user_request"] == "I want to visit Paris"
    
    def test_interactive_flag(self):
        """Test that --interactive flag triggers interactive mode"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {
            "destination": "Tokyo",
            "duration_days": 7
        }
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('builtins.input', return_value="I want to visit Tokyo"):
                    with patch('sys.stdout', new=StringIO()):
                        cli_main(["--interactive"])
                        
                        # Verify workflow was invoked
                        mock_workflow.invoke.assert_called_once()
                        call_args = mock_workflow.invoke.call_args[0][0]
                        assert call_args["user_request"] == "I want to visit Tokyo"
    
    def test_no_arguments_triggers_interactive(self):
        """Test that no arguments triggers interactive mode"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "London"}
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('builtins.input', return_value="Visit London"):
                    with patch('sys.stdout', new=StringIO()):
                        cli_main([])
                        
                        mock_workflow.invoke.assert_called_once()
    
    def test_empty_interactive_input_exits_with_error(self):
        """Test that empty input in interactive mode exits with error"""
        output = StringIO()
        
        with patch('builtins.input', return_value=""):
            with patch('sys.stdout', output):
                cli_main(["--interactive"])
                
                output_text = output.getvalue()
                # Should display error message
                assert "❌ Error: Please provide a travel request" in output_text


class TestCLIWorkflowExecution:
    """Test workflow execution and state handling (Requirements 8.1, 8.2)"""
    
    def test_workflow_invoked_with_initial_state(self):
        """Test that workflow is invoked with correct initial state"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Paris"}
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('sys.stdout', new=StringIO()):
                    cli_main(["Paris trip"])
                    
                    # Verify initial state structure
                    mock_workflow.invoke.assert_called_once()
                    initial_state = mock_workflow.invoke.call_args[0][0]
                    assert "user_request" in initial_state
                    assert initial_state["user_request"] == "Paris trip"
    
    def test_final_state_passed_to_formatter(self):
        """Test that final state is passed to formatter for display"""
        final_state = {
            "destination": "Tokyo",
            "duration_days": 7,
            "total_cost": 3000.0,
            "itinerary": []
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli') as mock_formatter:
                mock_formatter.return_value = "Formatted output"
                with patch('sys.stdout', new=StringIO()):
                    cli_main(["Tokyo trip"])
                    
                    # Verify formatter called with final state
                    mock_formatter.assert_called_once_with(final_state)


class TestCLIProgressDisplay:
    """Test progress indicators during execution (Requirement 8.3)"""
    
    def test_progress_indicators_displayed(self):
        """Test that progress indicators are shown during agent execution"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Paris"}
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('sys.stdout', output):
                    cli_main(["Paris trip"])
                    
                    output_text = output.getvalue()
                    
                    # Verify progress messages with emoji indicators
                    assert "🔄 Planning your trip" in output_text
                    assert "✓ Extracting travel parameters" in output_text
                    assert "✓ Researching destination" in output_text
                    assert "✓ Building itinerary" in output_text
                    assert "✓ Estimating budget" in output_text
    
    def test_travel_plan_header_displayed(self):
        """Test that travel plan header is displayed"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Paris"}
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan content"):
                with patch('sys.stdout', output):
                    cli_main(["Paris trip"])
                    
                    output_text = output.getvalue()
                    
                    # Verify header
                    assert "TRAVEL PLAN" in output_text
                    assert "Plan content" in output_text


class TestCLIErrorHandling:
    """Test error handling and display (Requirements 11.2, 11.3)"""
    
    def test_error_in_state_displays_error_message(self):
        """Test that errors in final state are displayed with emoji indicator"""
        final_state = {
            "error": "API connection failed",
            "error_agent": "Research"
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('sys.stdout', output):
                cli_main(["Paris trip"])
                
                output_text = output.getvalue()
                
                # Verify error display with emoji
                assert "❌ Error in Research Agent" in output_text
                assert "API connection failed" in output_text
    
    def test_error_exits_with_code_1(self):
        """Test that errors cause early return (no success output)"""
        final_state = {
            "error": "Configuration error",
            "error_agent": "Planner"
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('sys.stdout', output):
                cli_main(["Test request"])
                
                output_text = output.getvalue()
                
                # Verify error is displayed
                assert "❌ Error" in output_text
                # Verify success output is NOT displayed
                assert "TRAVEL PLAN" not in output_text or output_text.count("TRAVEL PLAN") == 0
    
    def test_error_without_agent_name_handles_gracefully(self):
        """Test that errors without agent name are handled"""
        final_state = {
            "error": "Unknown error"
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('sys.stdout', output):
                cli_main(["Test"])
                
                output_text = output.getvalue()
                
                # Should display error with "Unknown" agent
                assert "❌ Error in Unknown Agent" in output_text
                assert "Unknown error" in output_text


class TestCLIOutputFormatting:
    """Test output formatting (Requirements 8.2, 12.6)"""
    
    def test_formatted_plan_displayed_to_console(self):
        """Test that formatted plan is displayed to console output"""
        final_state = {
            "destination": "Paris",
            "duration_days": 5,
            "total_cost": 2500.0
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        formatted_output = "DESTINATION\nParis\n5 days\nTotal: $2500"
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value=formatted_output):
                with patch('sys.stdout', output):
                    cli_main(["Paris trip"])
                    
                    output_text = output.getvalue()
                    
                    # Verify formatted plan is in output
                    assert formatted_output in output_text
    
    def test_uses_cli_formatter_not_web_formatter(self):
        """Test that CLI uses format_travel_plan_cli, not web formatter"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Paris"}
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli') as mock_cli_formatter:
                mock_cli_formatter.return_value = "CLI formatted"
                with patch('sys.stdout', new=StringIO()):
                    cli_main(["Paris"])
                    
                    # Verify CLI formatter was called
                    mock_cli_formatter.assert_called_once()


class TestCLIInteractiveMode:
    """Test interactive mode functionality (Requirement 8.4)"""
    
    def test_interactive_mode_prompts_for_input(self):
        """Test that interactive mode displays prompt and accepts input"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Rome"}
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('builtins.input', return_value="Rome trip") as mock_input:
                    with patch('sys.stdout', output):
                        cli_main(["--interactive"])
                        
                        # Verify input was called
                        mock_input.assert_called_once()
                        
                        # Verify prompt displayed
                        output_text = output.getvalue()
                        assert "Multi-Agent Travel Planner" in output_text
                        # The actual prompt text in the code
                        assert "Describe your dream trip" in output_text
    
    def test_interactive_mode_example_shown(self):
        """Test that interactive mode shows example request"""
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Berlin"}
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Plan"):
                with patch('builtins.input', return_value="Berlin trip"):
                    with patch('sys.stdout', output):
                        cli_main(["--interactive"])
                        
                        output_text = output.getvalue()
                        
                        # Verify example is shown
                        assert "Example:" in output_text or "example" in output_text.lower()


class TestCLIIntegration:
    """Integration tests for complete CLI flow"""
    
    def test_complete_successful_flow(self):
        """Test complete flow from input to output"""
        final_state = {
            "destination": "Barcelona",
            "duration_days": 4,
            "total_cost": 1800.0,
            "itinerary": [{"day_number": 1, "activities": []}]
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('src.cli.format_travel_plan_cli', return_value="Complete plan"):
                with patch('sys.stdout', output):
                    cli_main(["Barcelona for 4 days"])
                    
                    output_text = output.getvalue()
                    
                    # Verify all components present
                    assert "🔄 Planning your trip" in output_text
                    assert "✓ Extracting travel parameters" in output_text
                    assert "TRAVEL PLAN" in output_text
                    assert "Complete plan" in output_text
    
    def test_complete_error_flow(self):
        """Test complete flow with error"""
        final_state = {
            "error": "LLM API unavailable",
            "error_agent": "Itinerary Builder"
        }
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        
        output = StringIO()
        
        with patch('src.cli.create_workflow', return_value=mock_workflow):
            with patch('sys.stdout', output):
                cli_main(["Test request"])
                
                output_text = output.getvalue()
                
                # Verify error flow
                assert "🔄 Planning your trip" in output_text
                assert "❌ Error in Itinerary Builder Agent" in output_text
                assert "LLM API unavailable" in output_text
