"""
Unit tests for Budget Estimator Agent

Tests the budget estimator agent's ability to calculate cost estimates,
assess budget feasibility, and generate recommendations when costs exceed budget.
"""

import pytest
from unittest.mock import Mock, patch
from langchain_core.messages import AIMessage

from src.agents.budget_estimator import budget_estimator_agent
from src.state import TravelState


class TestBudgetEstimatorAgent:
    """Test suite for budget_estimator_agent function."""
    
    def test_estimate_all_cost_categories(self):
        """Test that all cost categories are estimated."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 800.0,
            "transportation_cost": 1200.0,
            "activity_cost": 400.0,
            "meal_cost": 600.0,
            "total_cost": 3000.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Paris",
                "duration_days": 5,
                "itinerary": [
                    {"day_number": 1, "activities": [{"activity": "Eiffel Tower", "location": "Paris"}]},
                    {"day_number": 2, "activities": [{"activity": "Louvre Museum", "location": "Paris"}]}
                ],
                "budget": 3500.0
            }
            
            result = budget_estimator_agent(state)
            
            assert result["accommodation_cost"] == 800.0
            assert result["transportation_cost"] == 1200.0
            assert result["activity_cost"] == 400.0
            assert result["meal_cost"] == 600.0
            assert result["total_cost"] == 3000.0
    
    def test_calculate_total_cost(self):
        """Test that total cost is sum of all categories."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 1000.0,
            "transportation_cost": 1500.0,
            "activity_cost": 500.0,
            "meal_cost": 700.0,
            "total_cost": 3700.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Tokyo",
                "duration_days": 7,
                "itinerary": [],
                "budget": 4000.0
            }
            
            result = budget_estimator_agent(state)
            
            # Verify total equals sum of categories
            expected_total = (
                result["accommodation_cost"] +
                result["transportation_cost"] +
                result["activity_cost"] +
                result["meal_cost"]
            )
            assert result["total_cost"] == expected_total
            assert result["total_cost"] == 3700.0
    
    def test_budget_feasible_when_within_budget(self):
        """Test that budget_feasible is true when total cost is within budget."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 600.0,
            "transportation_cost": 800.0,
            "activity_cost": 300.0,
            "meal_cost": 400.0,
            "total_cost": 2100.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Barcelona",
                "duration_days": 4,
                "itinerary": [],
                "budget": 2500.0
            }
            
            result = budget_estimator_agent(state)
            
            assert result["budget_feasible"] is True
            assert result["total_cost"] < state["budget"]
            assert result["budget_recommendations"] is None
    
    def test_budget_not_feasible_when_over_budget(self):
        """Test that budget_feasible is false when total cost exceeds budget."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 1200.0,
            "transportation_cost": 1800.0,
            "activity_cost": 600.0,
            "meal_cost": 800.0,
            "total_cost": 4400.0,
            "budget_feasible": false,
            "budget_recommendations": [
                "Stay in hostels instead of hotels to save approximately $400",
                "Use public transportation instead of taxis to save $200",
                "Reduce dining at expensive restaurants to save $300"
            ]
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "London",
                "duration_days": 6,
                "itinerary": [],
                "budget": 3000.0
            }
            
            result = budget_estimator_agent(state)
            
            assert result["budget_feasible"] is False
            assert result["total_cost"] > state["budget"]
            assert result["budget_recommendations"] is not None
            assert len(result["budget_recommendations"]) > 0
    
    def test_generate_recommendations_when_over_budget(self):
        """Test that specific recommendations are generated when over budget."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 1500.0,
            "transportation_cost": 2000.0,
            "activity_cost": 700.0,
            "meal_cost": 900.0,
            "total_cost": 5100.0,
            "budget_feasible": false,
            "budget_recommendations": [
                "Consider budget hotels or Airbnb to save $500",
                "Book flights in advance or use budget airlines to save $400",
                "Skip some paid attractions and explore free activities to save $200",
                "Eat at local cafes instead of restaurants to save $300",
                "Reduce trip duration by 1-2 days to save $400"
            ]
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "New York",
                "duration_days": 7,
                "itinerary": [],
                "budget": 4000.0
            }
            
            result = budget_estimator_agent(state)
            
            assert result["budget_feasible"] is False
            assert len(result["budget_recommendations"]) >= 3
            # Verify recommendations are specific and actionable
            for rec in result["budget_recommendations"]:
                assert isinstance(rec, str)
                assert len(rec) > 10  # Should be meaningful text
    
    def test_no_budget_provided_defaults_to_feasible(self):
        """Test that budget_feasible is true when no budget is provided."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 900.0,
            "transportation_cost": 1300.0,
            "activity_cost": 450.0,
            "meal_cost": 650.0,
            "total_cost": 3300.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Rome",
                "duration_days": 5,
                "itinerary": []
                # No budget field
            }
            
            result = budget_estimator_agent(state)
            
            assert result["budget_feasible"] is True
            assert result["budget_recommendations"] is None
    
    def test_estimate_based_on_itinerary_activities(self):
        """Test that activity costs are based on itinerary."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 700.0,
            "transportation_cost": 1000.0,
            "activity_cost": 550.0,
            "meal_cost": 500.0,
            "total_cost": 2750.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Amsterdam",
                "duration_days": 5,
                "itinerary": [
                    {
                        "day_number": 1,
                        "activities": [
                            {"activity": "Van Gogh Museum", "location": "Amsterdam"},
                            {"activity": "Canal cruise", "location": "Amsterdam"}
                        ]
                    },
                    {
                        "day_number": 2,
                        "activities": [
                            {"activity": "Anne Frank House", "location": "Amsterdam"},
                            {"activity": "Rijksmuseum", "location": "Amsterdam"}
                        ]
                    }
                ],
                "budget": 3000.0
            }
            
            result = budget_estimator_agent(state)
            
            # Verify activity cost is reasonable for the activities
            assert result["activity_cost"] > 0
            assert result["total_cost"] == 2750.0
    
    def test_handle_markdown_code_blocks(self):
        """Test that markdown code blocks in LLM response are handled."""
        mock_response = AIMessage(content="""```json
{
    "accommodation_cost": 850.0,
    "transportation_cost": 1100.0,
    "activity_cost": 400.0,
    "meal_cost": 550.0,
    "total_cost": 2900.0,
    "budget_feasible": true,
    "budget_recommendations": null
}
```""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Berlin",
                "duration_days": 5,
                "itinerary": [],
                "budget": 3000.0
            }
            
            result = budget_estimator_agent(state)
            
            assert result["accommodation_cost"] == 850.0
            assert result["total_cost"] == 2900.0
            assert result["budget_feasible"] is True
    
    def test_cost_values_are_floats(self):
        """Test that all cost values are properly converted to floats."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 1000,
            "transportation_cost": 1500,
            "activity_cost": 500,
            "meal_cost": 700,
            "total_cost": 3700,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Sydney",
                "duration_days": 7,
                "itinerary": [],
                "budget": 4000.0
            }
            
            result = budget_estimator_agent(state)
            
            # Verify all costs are floats
            assert isinstance(result["accommodation_cost"], float)
            assert isinstance(result["transportation_cost"], float)
            assert isinstance(result["activity_cost"], float)
            assert isinstance(result["meal_cost"], float)
            assert isinstance(result["total_cost"], float)
    
    def test_budget_feasible_is_boolean(self):
        """Test that budget_feasible is properly converted to boolean."""
        mock_response = AIMessage(content="""{
            "accommodation_cost": 600.0,
            "transportation_cost": 900.0,
            "activity_cost": 300.0,
            "meal_cost": 400.0,
            "total_cost": 2200.0,
            "budget_feasible": true,
            "budget_recommendations": null
        }""")
        
        with patch('src.agents.budget_estimator.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Prague",
                "duration_days": 4,
                "itinerary": [],
                "budget": 2500.0
            }
            
            result = budget_estimator_agent(state)
            
            assert isinstance(result["budget_feasible"], bool)
            assert result["budget_feasible"] is True
