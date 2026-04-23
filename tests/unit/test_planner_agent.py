"""
Unit tests for Planner Agent

Tests the planner agent's ability to extract structured travel parameters
from natural language input, handle missing information with defaults,
and document assumptions.
"""

import pytest
from unittest.mock import Mock, patch
from langchain_core.messages import AIMessage

from src.agents.planner import planner_agent
from src.state import TravelState


class TestPlannerAgent:
    """Test suite for planner_agent function."""
    
    def test_extract_complete_travel_parameters(self):
        """Test extraction when all parameters are provided."""
        # Mock LLM response with complete information
        mock_response = AIMessage(content="""{
            "destination": "Paris",
            "start_date": "2024-06-01",
            "end_date": "2024-06-05",
            "duration_days": 5,
            "budget": 3000.0,
            "preferences": ["museums", "food", "architecture"],
            "assumptions": []
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "I want to visit Paris from June 1-5, 2024 with a budget of $3000. I love museums, food, and architecture."
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "Paris"
            assert result["start_date"] == "2024-06-01"
            assert result["end_date"] == "2024-06-05"
            assert result["duration_days"] == 5
            assert result["budget"] == 3000.0
            assert "museums" in result["preferences"]
            assert "food" in result["preferences"]
            assert "architecture" in result["preferences"]
    
    def test_default_duration_when_not_specified(self):
        """Test that duration defaults to 7 days when not specified."""
        mock_response = AIMessage(content="""{
            "destination": "Tokyo",
            "start_date": null,
            "end_date": null,
            "duration_days": 7,
            "budget": null,
            "preferences": ["culture"],
            "assumptions": ["Assumed 7-day duration as not specified"]
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "I want to visit Tokyo"
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "Tokyo"
            assert result["duration_days"] == 7
            assert result["start_date"] is None
            assert result["end_date"] is None
            assert len(result["assumptions"]) > 0
    
    def test_extract_budget_optional(self):
        """Test that budget is optional and can be None."""
        mock_response = AIMessage(content="""{
            "destination": "Barcelona",
            "start_date": null,
            "end_date": null,
            "duration_days": 4,
            "budget": null,
            "preferences": ["beaches", "nightlife"],
            "assumptions": ["No budget specified"]
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "4 days in Barcelona, love beaches and nightlife"
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "Barcelona"
            assert result["duration_days"] == 4
            assert result["budget"] is None
            assert "beaches" in result["preferences"]
            assert "nightlife" in result["preferences"]
    
    def test_extract_preferences_list(self):
        """Test extraction of multiple preferences."""
        mock_response = AIMessage(content="""{
            "destination": "New York",
            "start_date": null,
            "end_date": null,
            "duration_days": 7,
            "budget": 5000.0,
            "preferences": ["museums", "broadway", "food", "shopping", "parks"],
            "assumptions": []
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "Week in NYC, $5000 budget. Want to see museums, Broadway shows, try great food, shop, and visit parks."
            }
            
            result = planner_agent(state)
            
            assert len(result["preferences"]) == 5
            assert "museums" in result["preferences"]
            assert "broadway" in result["preferences"]
            assert "food" in result["preferences"]
    
    def test_document_assumptions(self):
        """Test that assumptions are documented when information is ambiguous."""
        mock_response = AIMessage(content="""{
            "destination": "London",
            "start_date": null,
            "end_date": null,
            "duration_days": 7,
            "budget": null,
            "preferences": [],
            "assumptions": [
                "Assumed 7-day duration as not specified",
                "No budget constraint provided",
                "No specific preferences mentioned"
            ]
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "I want to visit London"
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "London"
            assert len(result["assumptions"]) >= 1
            assert any("7-day" in assumption or "duration" in assumption.lower() 
                      for assumption in result["assumptions"])
    
    def test_handle_markdown_code_blocks(self):
        """Test that markdown code blocks in LLM response are handled."""
        mock_response = AIMessage(content="""```json
{
    "destination": "Rome",
    "start_date": "2024-09-15",
    "end_date": "2024-09-20",
    "duration_days": 6,
    "budget": 2500.0,
    "preferences": ["history", "food"],
    "assumptions": []
}
```""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "Rome trip September 15-20, $2500, interested in history and food"
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "Rome"
            assert result["duration_days"] == 6
            assert result["budget"] == 2500.0
    
    def test_empty_preferences_list(self):
        """Test handling when no preferences are mentioned."""
        mock_response = AIMessage(content="""{
            "destination": "Berlin",
            "start_date": null,
            "end_date": null,
            "duration_days": 5,
            "budget": 1500.0,
            "preferences": [],
            "assumptions": ["No specific preferences mentioned"]
        }""")
        
        with patch('src.agents.planner.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "user_request": "5 days in Berlin, budget $1500"
            }
            
            result = planner_agent(state)
            
            assert result["destination"] == "Berlin"
            assert result["preferences"] == []
            assert result["duration_days"] == 5
