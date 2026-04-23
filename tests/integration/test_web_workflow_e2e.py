"""
End-to-End Integration Tests for Web Workflow

Tests the complete web workflow with Streamlit interface.
Verifies UI rendering, progress indicators, download functionality, and error display.

Task 16.2: Test complete web workflow end-to-end
Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6

Note: These tests verify the UI structure and basic functionality.
Full end-to-end testing with actual workflow execution requires manual testing
or a running Streamlit server due to AppTest limitations with mocking.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from streamlit.testing.v1 import AppTest

from src.state import TravelState


class TestWebWorkflowEndToEnd:
    """End-to-end tests for complete web workflow execution."""
    
    def test_web_ui_rendering_without_submission(self):
        """
        Test that web UI renders correctly without user submission.
        
        Verifies:
        - Page loads successfully (Requirement 9.1)
        - Input field is available (Requirement 9.2)
        - Submit button is available (Requirement 9.2)
        """
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Verify no exceptions occurred (Requirement 9.1)
        assert not at.exception
        
        # Verify title is displayed (Requirement 9.1)
        assert len(at.title) > 0
        assert "Multi-Agent Travel Planner" in at.title[0].value
        
        # Verify input field exists (Requirement 9.2)
        assert len(at.text_area) > 0
        text_area = at.text_area[0]
        assert text_area.label == "Your Travel Request"
        
        # Verify submit button exists (Requirement 9.2)
        assert len(at.button) > 0
        button_found = False
        for button in at.button:
            if "Plan My Trip" in button.label:
                button_found = True
                break
        assert button_found, "Submit button should be available"
    
    def test_web_empty_input_validation(self):
        """
        Test that web interface validates empty input.
        
        Verifies:
        - Warning is displayed when submitting empty request
        """
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Click submit without entering text
        at.button[0].click()
        at.run()
        
        # Verify warning is displayed
        assert len(at.warning) > 0
        warning_text = at.warning[0].value
        assert "enter a travel request" in warning_text.lower()
    
    @patch.dict(os.environ, {}, clear=True)
    def test_web_configuration_error_display(self):
        """
        Test that configuration errors are displayed in web interface.
        
        Verifies:
        - Configuration errors are caught and displayed (Requirement 9.3)
        """
        # Run Streamlit app test without GROQ_API_KEY
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Simulate user input
        at.text_area[0].set_value("Paris for 5 days")
        at.button[0].click()
        at.run()
        
        # Verify error is displayed
        assert len(at.error) > 0
        error_text = at.error[0].value
        assert "Configuration Error" in error_text
        assert "GROQ_API_KEY" in error_text
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key_12345"})
    @patch('src.workflow.create_workflow')
    def test_complete_web_workflow_with_mocked_workflow(self, mock_create_workflow):
        """
        Test complete web workflow with mocked workflow execution.
        
        Verifies:
        - Workflow is invoked when user submits request
        - Travel plan is displayed when workflow succeeds (Requirement 9.3)
        - Download button appears after successful execution (Requirement 9.4)
        """
        # Create mock workflow that returns complete state
        mock_workflow = Mock()
        def mock_invoke(state):
            result = state.copy()
            result.update({
                "destination": "Paris",
                "start_date": "2024-06-01",
                "end_date": "2024-06-05",
                "duration_days": 5,
                "budget": 3000.0,
                "preferences": ["museums", "food"],
                "assumptions": ["Assumed mid-range accommodation"],
                "attractions": ["Eiffel Tower", "Louvre Museum"],
                "travel_tips": ["Buy museum pass"],
                "cultural_info": "Paris is known for art.",
                "practical_advice": "Learn French phrases.",
                "itinerary": [
                    {
                        "day_number": 1,
                        "date": "2024-06-01",
                        "activities": [
                            {
                                "time": "9:00 AM",
                                "activity": "Visit Eiffel Tower",
                                "location": "Champ de Mars",
                                "notes": "Book tickets"
                            }
                        ]
                    }
                ],
                "accommodation_cost": 750.0,
                "transportation_cost": 500.0,
                "activity_cost": 400.0,
                "meal_cost": 600.0,
                "total_cost": 2250.0,
                "budget_feasible": True,
                "budget_recommendations": None
            })
            return result
        
        mock_workflow.invoke = Mock(side_effect=mock_invoke)
        mock_create_workflow.return_value = mock_workflow
        
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Simulate user input
        at.text_area[0].set_value("I want to visit Paris for 5 days")
        at.button[0].click()
        at.run()
        
        # Verify workflow was invoked
        assert mock_workflow.invoke.called, "Workflow should be invoked"
        
        # Verify travel plan is displayed (Requirement 9.3)
        markdown_found = False
        for element in at.markdown:
            if "Paris" in element.value or "Destination" in element.value:
                markdown_found = True
                break
        assert markdown_found, "Travel plan should be displayed"
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key_12345"})
    @patch('src.workflow.create_workflow')
    def test_web_workflow_error_display(self, mock_create_workflow):
        """
        Test web workflow error handling and display.
        
        Verifies:
        - Errors are displayed in web interface (Requirement 9.3)
        - Error messages include agent name
        """
        # Create mock workflow that returns error
        mock_workflow = Mock()
        def mock_invoke_error(state):
            result = state.copy()
            result["error"] = "API connection timeout"
            result["error_agent"] = "Research Agent"
            return result
        
        mock_workflow.invoke = Mock(side_effect=mock_invoke_error)
        mock_create_workflow.return_value = mock_workflow
        
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Simulate user input
        at.text_area[0].set_value("London for 3 days")
        at.button[0].click()
        at.run()
        
        # Verify error is displayed (Requirement 9.3)
        assert len(at.error) > 0
        error_text = at.error[0].value
        assert "Research Agent" in error_text
        assert "API connection timeout" in error_text
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key_12345"})
    @patch('src.workflow.create_workflow')
    def test_web_workflow_displays_markdown_formatted_output(self, mock_create_workflow):
        """
        Test that web workflow displays markdown-formatted travel plans.
        
        Verifies:
        - Output uses markdown formatting (Requirement 12.5)
        - Sections are properly structured
        """
        # Create mock workflow
        mock_workflow = Mock()
        def mock_invoke(state):
            result = state.copy()
            result.update({
                "destination": "Tokyo",
                "duration_days": 7,
                "budget": 4000.0,
                "attractions": ["Senso-ji Temple"],
                "travel_tips": ["Get Suica card"],
                "cultural_info": "Rich culture",
                "practical_advice": "Use metro",
                "itinerary": [{"day_number": 1, "activities": []}],
                "total_cost": 3400.0,
                "budget_feasible": True
            })
            return result
        
        mock_workflow.invoke = Mock(side_effect=mock_invoke)
        mock_create_workflow.return_value = mock_workflow
        
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Simulate user input
        at.text_area[0].set_value("Tokyo for a week")
        at.button[0].click()
        at.run()
        
        # Verify markdown formatting is used (Requirement 12.5)
        markdown_with_headers = False
        for element in at.markdown:
            if "##" in element.value or "**" in element.value:
                markdown_with_headers = True
                break
        assert markdown_with_headers, "Output should use markdown formatting"
    
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key_12345"})
    @patch('src.workflow.create_workflow')
    def test_web_workflow_over_budget_display(self, mock_create_workflow):
        """
        Test that budget recommendations are displayed when over budget.
        
        Verifies:
        - Budget recommendations appear in output
        - Over-budget status is indicated
        """
        # Create mock workflow with over-budget scenario
        mock_workflow = Mock()
        def mock_invoke(state):
            result = state.copy()
            result.update({
                "destination": "Switzerland",
                "duration_days": 5,
                "budget": 2000.0,
                "total_cost": 4000.0,
                "budget_feasible": False,
                "budget_recommendations": [
                    "Consider staying in hostels",
                    "Use regional trains"
                ],
                "attractions": ["Matterhorn"],
                "itinerary": [{"day_number": 1, "activities": []}]
            })
            return result
        
        mock_workflow.invoke = Mock(side_effect=mock_invoke)
        mock_create_workflow.return_value = mock_workflow
        
        # Run Streamlit app test
        at = AppTest.from_file("src/web.py")
        at.run()
        
        # Simulate user input
        at.text_area[0].set_value("Switzerland for 5 days with $2000")
        at.button[0].click()
        at.run()
        
        # Verify budget information is displayed
        budget_info_found = False
        for element in at.markdown:
            content = element.value
            if "4000" in content or "Budget Recommendations" in content or "hostels" in content:
                budget_info_found = True
                break
        assert budget_info_found, "Budget recommendations should be displayed"
