"""
End-to-End Integration Tests for CLI Workflow

Tests the complete CLI workflow with all agents executing in sequence.
Verifies output formatting, error handling, and progress indicators.

Task 16.1: Test complete CLI workflow end-to-end
Requirements: 8.1, 8.2, 8.3, 8.4
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO

from src.cli import cli_main
from src.state import TravelState


class TestCLIWorkflowEndToEnd:
    """End-to-end tests for complete CLI workflow execution."""
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_complete_workflow_with_all_agents(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test complete CLI workflow with all agents executing in sequence.
        
        Verifies:
        - All agents execute in correct order (Requirement 8.1)
        - Output is formatted and displayed (Requirement 8.2)
        - Progress indicators are shown (Requirement 8.3)
        - Workflow completes successfully (Requirement 8.4)
        """
        # Configure mock agents to simulate real workflow
        def planner_side_effect(state):
            state["destination"] = "Paris"
            state["start_date"] = "2024-06-01"
            state["end_date"] = "2024-06-05"
            state["duration_days"] = 5
            state["budget"] = 3000.0
            state["preferences"] = ["museums", "food", "architecture"]
            state["assumptions"] = ["Assumed mid-range accommodation"]
            return state
        
        def research_side_effect(state):
            state["attractions"] = [
                "Eiffel Tower",
                "Louvre Museum",
                "Notre-Dame Cathedral",
                "Arc de Triomphe"
            ]
            state["travel_tips"] = [
                "Buy museum pass in advance",
                "Use metro for transportation"
            ]
            state["cultural_info"] = "Paris is known for art, fashion, and cuisine."
            state["practical_advice"] = "Learn basic French phrases."
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = [
                {
                    "day_number": 1,
                    "date": "2024-06-01",
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Visit Eiffel Tower",
                            "location": "Champ de Mars",
                            "notes": "Book tickets online"
                        },
                        {
                            "time": "2:00 PM",
                            "activity": "Lunch at local bistro",
                            "location": "Latin Quarter",
                            "notes": "Try French cuisine"
                        }
                    ]
                },
                {
                    "day_number": 2,
                    "date": "2024-06-02",
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Explore Louvre Museum",
                            "location": "Louvre",
                            "notes": "Arrive early"
                        }
                    ]
                }
            ]
            return state
        
        def budget_side_effect(state):
            state["accommodation_cost"] = 750.0
            state["transportation_cost"] = 500.0
            state["activity_cost"] = 400.0
            state["meal_cost"] = 600.0
            state["total_cost"] = 2250.0
            state["budget_feasible"] = True
            state["budget_recommendations"] = None
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        # Capture output
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["I want to visit Paris for 5 days in June with a budget of $3000"])
        
        output_text = output.getvalue()
        
        # Verify all agents executed (Requirement 8.1)
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
        
        # Verify progress indicators displayed (Requirement 8.3)
        assert "🔄 Planning your trip" in output_text
        assert "✓ Extracting travel parameters" in output_text
        assert "✓ Researching destination" in output_text
        assert "✓ Building itinerary" in output_text
        assert "✓ Estimating budget" in output_text
        
        # Verify output formatting (Requirement 8.2)
        assert "TRAVEL PLAN" in output_text
        assert "Paris" in output_text
        
        # Verify no errors occurred (Requirement 8.4)
        assert "❌ Error" not in output_text
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_with_over_budget_scenario(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test CLI workflow when estimated cost exceeds budget.
        
        Verifies that budget recommendations are displayed when
        the trip exceeds the user's budget constraint.
        """
        # Configure agents with over-budget scenario
        def planner_side_effect(state):
            state["destination"] = "Tokyo"
            state["duration_days"] = 7
            state["budget"] = 2000.0
            state["preferences"] = ["temples", "food"]
            state["assumptions"] = []
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Senso-ji Temple", "Tokyo Tower"]
            state["travel_tips"] = ["Get Suica card"]
            state["cultural_info"] = "Rich culture"
            state["practical_advice"] = "Use metro"
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = [{"day_number": 1, "activities": []}]
            return state
        
        def budget_side_effect(state):
            state["accommodation_cost"] = 1400.0
            state["transportation_cost"] = 1200.0
            state["activity_cost"] = 500.0
            state["meal_cost"] = 700.0
            state["total_cost"] = 3800.0
            state["budget_feasible"] = False
            state["budget_recommendations"] = [
                "Consider hostels instead of hotels",
                "Use local transportation",
                "Eat at local restaurants"
            ]
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Tokyo for a week with $2000 budget"])
        
        output_text = output.getvalue()
        
        # Verify workflow completed
        assert "TRAVEL PLAN" in output_text
        assert "Tokyo" in output_text
        
        # Verify budget information displayed
        assert "3800" in output_text or "$3,800" in output_text
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_with_agent_error(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test CLI workflow error handling when an agent fails.
        
        Verifies:
        - Error is captured and displayed (Requirement 8.2)
        - Error message includes agent name (Requirement 8.3)
        - Workflow completes despite error (Requirement 8.4)
        """
        # Configure planner to succeed
        def planner_side_effect(state):
            state["destination"] = "London"
            state["duration_days"] = 3
            return state
        
        # Configure research to fail
        def research_side_effect(state):
            raise Exception("API connection timeout")
        
        # Configure remaining agents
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
            cli_main(["London for 3 days"])
        
        output_text = output.getvalue()
        
        # Verify error displayed with agent name (Requirements 8.2, 8.3)
        assert "❌ Error in Research Agent" in output_text
        assert "API connection timeout" in output_text
        
        # Verify progress indicators still shown (Requirement 8.3)
        assert "🔄 Planning your trip" in output_text
        
        # Verify travel plan NOT displayed on error (Requirement 8.4)
        # The error path should not show the success output
        assert output_text.count("TRAVEL PLAN") == 0 or "TRAVEL PLAN" not in output_text
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_with_long_duration_trip(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test CLI workflow with a trip longer than 7 days.
        
        Verifies that the system handles multi-week trips correctly.
        """
        # Configure agents for 10-day trip
        def planner_side_effect(state):
            state["destination"] = "Italy"
            state["duration_days"] = 10
            state["budget"] = 5000.0
            state["preferences"] = ["history", "art", "food"]
            state["assumptions"] = []
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Colosseum", "Vatican", "Venice"]
            state["travel_tips"] = ["Book trains in advance"]
            state["cultural_info"] = "Rich history"
            state["practical_advice"] = "Learn Italian basics"
            return state
        
        def itinerary_side_effect(state):
            # Create 10 days of activities
            state["itinerary"] = [
                {
                    "day_number": i,
                    "date": f"2024-07-{i:02d}",
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": f"Day {i} activity",
                            "location": "Various",
                            "notes": "Explore"
                        }
                    ]
                }
                for i in range(1, 11)
            ]
            return state
        
        def budget_side_effect(state):
            state["accommodation_cost"] = 2000.0
            state["transportation_cost"] = 800.0
            state["activity_cost"] = 600.0
            state["meal_cost"] = 1200.0
            state["total_cost"] = 4600.0
            state["budget_feasible"] = True
            state["budget_recommendations"] = None
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Italy for 10 days"])
        
        output_text = output.getvalue()
        
        # Verify workflow completed successfully
        assert "TRAVEL PLAN" in output_text
        assert "Italy" in output_text
        assert "10" in output_text  # Duration should be mentioned
        
        # Verify all agents executed
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_interactive_mode_workflow(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test CLI workflow in interactive mode.
        
        Verifies:
        - Interactive prompt is displayed (Requirement 8.1)
        - User input is accepted (Requirement 8.1)
        - Workflow executes normally (Requirements 8.2, 8.3, 8.4)
        """
        # Configure agents
        def planner_side_effect(state):
            state["destination"] = "Barcelona"
            state["duration_days"] = 4
            state["budget"] = 2500.0
            state["preferences"] = ["beaches", "architecture"]
            state["assumptions"] = []
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Sagrada Familia", "Park Güell"]
            state["travel_tips"] = ["Visit Gaudi buildings"]
            state["cultural_info"] = "Catalan culture"
            state["practical_advice"] = "Use metro"
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = [
                {
                    "day_number": 1,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Visit Sagrada Familia",
                            "location": "Barcelona",
                            "notes": "Book tickets"
                        }
                    ]
                }
            ]
            return state
        
        def budget_side_effect(state):
            state["accommodation_cost"] = 600.0
            state["transportation_cost"] = 400.0
            state["activity_cost"] = 300.0
            state["meal_cost"] = 500.0
            state["total_cost"] = 1800.0
            state["budget_feasible"] = True
            state["budget_recommendations"] = None
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('builtins.input', return_value="Barcelona for 4 days"):
            with patch('sys.stdout', output):
                cli_main(["--interactive"])
        
        output_text = output.getvalue()
        
        # Verify interactive prompt displayed (Requirement 8.1)
        assert "Multi-Agent Travel Planner" in output_text
        assert "Describe your dream trip" in output_text
        
        # Verify workflow executed (Requirements 8.2, 8.3, 8.4)
        assert "🔄 Planning your trip" in output_text
        assert "TRAVEL PLAN" in output_text
        assert "Barcelona" in output_text
        
        # Verify all agents executed
        mock_planner.assert_called_once()
        mock_research.assert_called_once()
        mock_itinerary.assert_called_once()
        mock_budget.assert_called_once()
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_output_formatting_structure(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """
        Test that CLI output follows correct formatting structure.
        
        Verifies:
        - Section headers are present (Requirement 8.2)
        - Clear separators used (Requirement 8.2)
        - Plain text formatting (Requirement 8.2)
        """
        # Configure minimal agents
        def planner_side_effect(state):
            state["destination"] = "Amsterdam"
            state["duration_days"] = 3
            return state
        
        def research_side_effect(state):
            state["attractions"] = ["Anne Frank House"]
            state["travel_tips"] = ["Rent a bike"]
            state["cultural_info"] = "Canal city"
            state["practical_advice"] = "Use trams"
            return state
        
        def itinerary_side_effect(state):
            state["itinerary"] = [{"day_number": 1, "activities": []}]
            return state
        
        def budget_side_effect(state):
            state["total_cost"] = 1500.0
            state["budget_feasible"] = True
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        output = StringIO()
        
        with patch('sys.stdout', output):
            cli_main(["Amsterdam for 3 days"])
        
        output_text = output.getvalue()
        
        # Verify formatting structure (Requirement 8.2)
        assert "=" * 60 in output_text  # Section separators
        assert "TRAVEL PLAN" in output_text  # Main header
        
        # Verify plain text formatting (no markdown)
        assert "**" not in output_text  # No markdown bold
        assert "##" not in output_text  # No markdown headers
