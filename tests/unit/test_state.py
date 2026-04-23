"""
Unit tests for the Travel State module.

Tests verify that TravelState TypedDict can be instantiated with various
field combinations and that type hints are correctly defined.
"""

import pytest
from src.state import TravelState


def test_travel_state_with_minimal_fields():
    """Test TravelState can be created with only user_request."""
    state: TravelState = {"user_request": "I want to visit Paris"}
    
    assert state["user_request"] == "I want to visit Paris"
    assert len(state) == 1


def test_travel_state_with_planner_fields():
    """Test TravelState can be populated with Planner Agent outputs."""
    state: TravelState = {
        "user_request": "I want to visit Tokyo for a week",
        "destination": "Tokyo",
        "start_date": "2024-06-01",
        "end_date": "2024-06-07",
        "duration_days": 7,
        "budget": 3000.0,
        "preferences": ["museums", "food tours"],
        "assumptions": ["Assuming mid-range accommodation"]
    }
    
    assert state["destination"] == "Tokyo"
    assert state["duration_days"] == 7
    assert state["budget"] == 3000.0
    assert len(state["preferences"]) == 2
    assert len(state["assumptions"]) == 1


def test_travel_state_with_research_fields():
    """Test TravelState can be populated with Research Agent outputs."""
    state: TravelState = {
        "user_request": "Visit Rome",
        "destination": "Rome",
        "duration_days": 5,
        "attractions": ["Colosseum", "Vatican", "Trevi Fountain"],
        "travel_tips": ["Buy skip-the-line tickets", "Wear comfortable shoes"],
        "cultural_info": "Rome is the capital of Italy with rich history.",
        "practical_advice": "Metro is efficient for getting around."
    }
    
    assert len(state["attractions"]) == 3
    assert len(state["travel_tips"]) == 2
    assert "Rome" in state["cultural_info"]
    assert "Metro" in state["practical_advice"]


def test_travel_state_with_itinerary_fields():
    """Test TravelState can be populated with Itinerary Builder outputs."""
    state: TravelState = {
        "user_request": "Barcelona trip",
        "destination": "Barcelona",
        "duration_days": 3,
        "itinerary": [
            {
                "day_number": 1,
                "date": "2024-07-01",
                "activities": [
                    {
                        "time": "9:00 AM",
                        "activity": "Visit Sagrada Familia",
                        "location": "Sagrada Familia",
                        "notes": "Book tickets in advance"
                    }
                ]
            }
        ]
    }
    
    assert len(state["itinerary"]) == 1
    assert state["itinerary"][0]["day_number"] == 1
    assert len(state["itinerary"][0]["activities"]) == 1


def test_travel_state_with_budget_fields():
    """Test TravelState can be populated with Budget Estimator outputs."""
    state: TravelState = {
        "user_request": "London vacation",
        "destination": "London",
        "duration_days": 5,
        "budget": 2500.0,
        "accommodation_cost": 800.0,
        "transportation_cost": 600.0,
        "activity_cost": 400.0,
        "meal_cost": 500.0,
        "total_cost": 2300.0,
        "budget_feasible": True,
        "budget_recommendations": None
    }
    
    assert state["accommodation_cost"] == 800.0
    assert state["transportation_cost"] == 600.0
    assert state["activity_cost"] == 400.0
    assert state["meal_cost"] == 500.0
    assert state["total_cost"] == 2300.0
    assert state["budget_feasible"] is True
    assert state["budget_recommendations"] is None


def test_travel_state_with_budget_over_limit():
    """Test TravelState with budget exceeded and recommendations."""
    state: TravelState = {
        "user_request": "Expensive trip",
        "budget": 2000.0,
        "total_cost": 2800.0,
        "budget_feasible": False,
        "budget_recommendations": [
            "Consider hostels instead of hotels",
            "Use public transportation",
            "Cook some meals"
        ]
    }
    
    assert state["budget_feasible"] is False
    assert len(state["budget_recommendations"]) == 3


def test_travel_state_with_error_fields():
    """Test TravelState can capture error information."""
    state: TravelState = {
        "user_request": "Invalid request",
        "error": "Unable to extract destination from request",
        "error_agent": "Planner"
    }
    
    assert state["error"] == "Unable to extract destination from request"
    assert state["error_agent"] == "Planner"


def test_travel_state_with_optional_none_values():
    """Test TravelState handles None values for optional fields."""
    state: TravelState = {
        "user_request": "Quick trip",
        "destination": "Berlin",
        "start_date": None,
        "end_date": None,
        "budget": None,
        "budget_recommendations": None,
        "error": None,
        "error_agent": None
    }
    
    assert state["start_date"] is None
    assert state["end_date"] is None
    assert state["budget"] is None
    assert state["budget_recommendations"] is None


def test_travel_state_incremental_population():
    """Test TravelState can be populated incrementally by agents."""
    # Start with user request
    state: TravelState = {"user_request": "I want to visit Paris"}
    
    # Planner Agent adds fields
    state["destination"] = "Paris"
    state["duration_days"] = 7
    state["preferences"] = ["art", "food"]
    state["assumptions"] = ["Assuming 7 days"]
    
    # Research Agent adds fields
    state["attractions"] = ["Eiffel Tower", "Louvre"]
    state["travel_tips"] = ["Buy museum pass"]
    state["cultural_info"] = "Paris is the capital of France"
    state["practical_advice"] = "Metro is convenient"
    
    # Itinerary Builder adds fields
    state["itinerary"] = [{"day_number": 1, "activities": []}]
    
    # Budget Estimator adds fields
    state["total_cost"] = 2500.0
    state["budget_feasible"] = True
    
    # Verify all fields are present
    assert "user_request" in state
    assert "destination" in state
    assert "attractions" in state
    assert "itinerary" in state
    assert "total_cost" in state


def test_travel_state_empty_lists():
    """Test TravelState handles empty lists correctly."""
    state: TravelState = {
        "user_request": "Simple trip",
        "preferences": [],
        "assumptions": [],
        "attractions": [],
        "travel_tips": []
    }
    
    assert state["preferences"] == []
    assert state["assumptions"] == []
    assert state["attractions"] == []
    assert state["travel_tips"] == []
