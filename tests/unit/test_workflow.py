"""
Unit tests for the workflow module.

Tests the workflow orchestration, agent sequencing, and error handling.
"""

import pytest
from unittest.mock import Mock, patch
from src.workflow import create_workflow, safe_agent_execution
from src.state import TravelState


class TestSafeAgentExecution:
    """Tests for the safe_agent_execution wrapper."""
    
    def test_successful_agent_execution(self):
        """Test that successful agent execution returns updated state."""
        # Create a mock agent that updates state
        def mock_agent(state: TravelState) -> TravelState:
            state["destination"] = "Paris"
            return state
        
        # Wrap with error handling
        safe_agent = safe_agent_execution(mock_agent, "Test Agent")
        
        # Execute
        initial_state: TravelState = {"user_request": "Visit Paris"}
        result = safe_agent(initial_state)
        
        # Verify state was updated and no error occurred
        assert result["destination"] == "Paris"
        assert "error" not in result
        assert "error_agent" not in result
    
    def test_agent_execution_with_error(self):
        """Test that agent errors are captured in state."""
        # Create a mock agent that raises an exception
        def failing_agent(state: TravelState) -> TravelState:
            raise ValueError("Test error message")
        
        # Wrap with error handling
        safe_agent = safe_agent_execution(failing_agent, "Failing Agent")
        
        # Execute
        initial_state: TravelState = {"user_request": "Visit Paris"}
        result = safe_agent(initial_state)
        
        # Verify error was captured
        assert result["error"] == "Test error message"
        assert result["error_agent"] == "Failing Agent"
    
    def test_agent_execution_preserves_existing_state(self):
        """Test that error handling preserves existing state fields."""
        # Create a mock agent that raises an exception
        def failing_agent(state: TravelState) -> TravelState:
            raise RuntimeError("Something went wrong")
        
        # Wrap with error handling
        safe_agent = safe_agent_execution(failing_agent, "Test Agent")
        
        # Execute with existing state
        initial_state: TravelState = {
            "user_request": "Visit Tokyo",
            "destination": "Tokyo",
            "duration_days": 7
        }
        result = safe_agent(initial_state)
        
        # Verify existing fields are preserved
        assert result["user_request"] == "Visit Tokyo"
        assert result["destination"] == "Tokyo"
        assert result["duration_days"] == 7
        assert result["error"] == "Something went wrong"
        assert result["error_agent"] == "Test Agent"


class TestCreateWorkflow:
    """Tests for the create_workflow function."""
    
    def test_workflow_creation(self):
        """Test that workflow is created successfully."""
        workflow = create_workflow()
        
        # Verify workflow is compiled and ready
        assert workflow is not None
        assert hasattr(workflow, 'invoke')
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_sequential_execution(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """Test that agents execute in correct sequential order."""
        # Track execution order
        execution_order = []
        
        # Configure mock agents to track execution
        def planner_side_effect(state):
            execution_order.append("planner")
            state["destination"] = "Paris"
            state["duration_days"] = 5
            return state
        
        def research_side_effect(state):
            execution_order.append("research")
            state["attractions"] = ["Eiffel Tower"]
            return state
        
        def itinerary_side_effect(state):
            execution_order.append("itinerary")
            state["itinerary"] = [{"day_number": 1}]
            return state
        
        def budget_side_effect(state):
            execution_order.append("budget")
            state["total_cost"] = 2500.0
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        # Create and execute workflow
        workflow = create_workflow()
        initial_state: TravelState = {"user_request": "Visit Paris for 5 days"}
        final_state = workflow.invoke(initial_state)
        
        # Verify execution order
        assert execution_order == ["planner", "research", "itinerary", "budget"]
        
        # Verify final state contains data from all agents
        assert final_state["destination"] == "Paris"
        assert final_state["attractions"] == ["Eiffel Tower"]
        assert final_state["itinerary"] == [{"day_number": 1}]
        assert final_state["total_cost"] == 2500.0
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_continues_after_agent_error(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """Test that workflow continues to END even when an agent fails."""
        # Track execution
        execution_order = []
        
        # Configure planner to succeed
        def planner_side_effect(state):
            execution_order.append("planner")
            state["destination"] = "Paris"
            return state
        
        # Configure research to fail
        def research_side_effect(state):
            execution_order.append("research")
            raise Exception("Research API failed")
        
        # Configure remaining agents to succeed
        def itinerary_side_effect(state):
            execution_order.append("itinerary")
            state["itinerary"] = []
            return state
        
        def budget_side_effect(state):
            execution_order.append("budget")
            state["total_cost"] = 0.0
            return state
        
        mock_planner.side_effect = planner_side_effect
        mock_research.side_effect = research_side_effect
        mock_itinerary.side_effect = itinerary_side_effect
        mock_budget.side_effect = budget_side_effect
        
        # Create and execute workflow
        workflow = create_workflow()
        initial_state: TravelState = {"user_request": "Visit Paris"}
        final_state = workflow.invoke(initial_state)
        
        # Verify all agents executed despite research failure
        assert execution_order == ["planner", "research", "itinerary", "budget"]
        
        # Verify error was captured
        assert final_state["error"] == "Research API failed"
        assert final_state["error_agent"] == "Research"
        
        # Verify planner data is still present
        assert final_state["destination"] == "Paris"
    
    @patch('src.workflow.planner_agent')
    @patch('src.workflow.research_agent')
    @patch('src.workflow.itinerary_builder_agent')
    @patch('src.workflow.budget_estimator_agent')
    def test_workflow_with_multiple_agent_errors(
        self,
        mock_budget,
        mock_itinerary,
        mock_research,
        mock_planner
    ):
        """Test that workflow continues when multiple agents fail."""
        # Configure multiple agents to fail
        mock_planner.side_effect = lambda state: {**state, "destination": "Paris"}
        mock_research.side_effect = Exception("Research failed")
        mock_itinerary.side_effect = Exception("Itinerary failed")
        mock_budget.side_effect = lambda state: {**state, "total_cost": 0.0}
        
        # Create and execute workflow
        workflow = create_workflow()
        initial_state: TravelState = {"user_request": "Visit Paris"}
        final_state = workflow.invoke(initial_state)
        
        # Verify an error was captured (last error overwrites previous ones)
        assert "error" in final_state
        assert "error_agent" in final_state
        # The last failing agent's error will be in the state
        assert final_state["error"] in ["Research failed", "Itinerary failed"]


class TestWorkflowIntegration:
    """Integration tests for the complete workflow."""
    
    @patch('src.agents.planner.create_llm')
    @patch('src.agents.research.create_llm')
    @patch('src.agents.itinerary_builder.create_llm')
    @patch('src.agents.budget_estimator.create_llm')
    def test_workflow_with_mocked_llm(
        self,
        mock_budget_llm,
        mock_itinerary_llm,
        mock_research_llm,
        mock_planner_llm
    ):
        """Test complete workflow execution with mocked LLM responses."""
        # Mock planner LLM response
        planner_response = Mock()
        planner_response.content = """{
            "destination": "Tokyo",
            "start_date": null,
            "end_date": null,
            "duration_days": 7,
            "budget": 5000.0,
            "preferences": ["temples", "food"],
            "assumptions": ["Assumed 7 days since duration not specified"]
        }"""
        mock_planner_llm.return_value.invoke.return_value = planner_response
        
        # Mock research LLM response
        research_response = Mock()
        research_response.content = """{
            "attractions": ["Senso-ji Temple", "Tokyo Tower"],
            "travel_tips": ["Get a Suica card", "Try local ramen"],
            "cultural_info": "Tokyo blends tradition and modernity.",
            "practical_advice": "Use the metro for transportation."
        }"""
        mock_research_llm.return_value.invoke.return_value = research_response
        
        # Mock itinerary LLM response
        itinerary_response = Mock()
        itinerary_response.content = """{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Visit Senso-ji Temple",
                            "location": "Asakusa",
                            "notes": "Arrive early to avoid crowds"
                        }
                    ]
                }
            ]
        }"""
        mock_itinerary_llm.return_value.invoke.return_value = itinerary_response
        
        # Mock budget LLM response
        budget_response = Mock()
        budget_response.content = """{
            "accommodation_cost": 1400.0,
            "transportation_cost": 1200.0,
            "activity_cost": 500.0,
            "meal_cost": 700.0,
            "total_cost": 3800.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }"""
        mock_budget_llm.return_value.invoke.return_value = budget_response
        
        # Execute workflow
        workflow = create_workflow()
        initial_state: TravelState = {"user_request": "I want to visit Tokyo"}
        final_state = workflow.invoke(initial_state)
        
        # Verify complete state
        assert final_state["destination"] == "Tokyo"
        assert final_state["duration_days"] == 7
        assert final_state["budget"] == 5000.0
        assert "Senso-ji Temple" in final_state["attractions"]
        assert len(final_state["itinerary"]) == 1
        assert final_state["total_cost"] == 3800.0
        assert final_state["budget_feasible"] is True
        assert "error" not in final_state
