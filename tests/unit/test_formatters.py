"""
Unit tests for formatters module.

Tests both CLI and web formatting functions with various state configurations.
"""

import pytest
from src.formatters import format_travel_plan_cli, format_travel_plan_web
from src.state import TravelState


@pytest.fixture
def complete_state() -> TravelState:
    """Complete travel state with all fields populated."""
    return TravelState(
        user_request="I want to visit Paris for 5 days",
        destination="Paris, France",
        start_date="2024-06-01",
        end_date="2024-06-05",
        duration_days=5,
        budget=3000.0,
        preferences=["museums", "cafes", "architecture"],
        assumptions=["Assuming mid-range accommodation", "Assuming public transport"],
        attractions=[
            "Eiffel Tower",
            "Louvre Museum",
            "Notre-Dame Cathedral",
            "Arc de Triomphe"
        ],
        travel_tips=[
            "Buy museum pass for savings",
            "Use metro for transportation",
            "Book restaurants in advance"
        ],
        cultural_info="Paris is known for its art, fashion, and cuisine. French is the primary language.",
        practical_advice="Metro is efficient and affordable. Tipping is not mandatory but appreciated.",
        itinerary=[
            {
                "day_number": 1,
                "date": "2024-06-01",
                "activities": [
                    {
                        "time": "9:00 AM",
                        "activity": "Visit Eiffel Tower",
                        "location": "Champ de Mars",
                        "notes": "Book tickets online to skip lines"
                    },
                    {
                        "time": "2:00 PM",
                        "activity": "Lunch at local cafe",
                        "location": "Latin Quarter",
                        "notes": "Try traditional French cuisine"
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
                        "notes": "Allocate 3-4 hours"
                    }
                ]
            }
        ],
        accommodation_cost=750.0,
        transportation_cost=200.0,
        activity_cost=300.0,
        meal_cost=500.0,
        total_cost=1750.0,
        budget_feasible=True,
        budget_recommendations=None
    )


@pytest.fixture
def minimal_state() -> TravelState:
    """Minimal travel state with only required fields."""
    return TravelState(
        user_request="Quick trip to Tokyo",
        destination="Tokyo",
        duration_days=3,
        preferences=[],
        assumptions=[],
        attractions=[],
        travel_tips=[],
        cultural_info="",
        practical_advice="",
        itinerary=[],
        accommodation_cost=0.0,
        transportation_cost=0.0,
        activity_cost=0.0,
        meal_cost=0.0,
        total_cost=0.0,
        budget_feasible=True
    )


@pytest.fixture
def over_budget_state() -> TravelState:
    """State where trip exceeds budget."""
    return TravelState(
        user_request="Luxury trip to Dubai",
        destination="Dubai",
        duration_days=7,
        budget=2000.0,
        preferences=["luxury"],
        assumptions=[],
        attractions=["Burj Khalifa"],
        travel_tips=["Dress modestly"],
        cultural_info="Islamic culture",
        practical_advice="Taxis are affordable",
        itinerary=[
            {
                "day_number": 1,
                "date": "2024-07-01",
                "activities": [
                    {
                        "time": "10:00 AM",
                        "activity": "Visit Burj Khalifa",
                        "location": "Downtown Dubai",
                        "notes": "Book observation deck tickets"
                    }
                ]
            }
        ],
        accommodation_cost=1500.0,
        transportation_cost=500.0,
        activity_cost=400.0,
        meal_cost=600.0,
        total_cost=3000.0,
        budget_feasible=False,
        budget_recommendations=[
            "Consider 3-star hotels instead of 5-star",
            "Use public transport instead of taxis",
            "Reduce dining at high-end restaurants"
        ]
    )


class TestFormatTravelPlanCLI:
    """Tests for CLI formatting function."""
    
    def test_complete_state_formatting(self, complete_state):
        """Test formatting with complete state data."""
        output = format_travel_plan_cli(complete_state)
        
        # Check section headers
        assert "DESTINATION" in output
        assert "DESTINATION RESEARCH" in output
        assert "ITINERARY" in output
        assert "BUDGET BREAKDOWN" in output
        
        # Check destination details
        assert "Paris, France" in output
        assert "5 days" in output
        assert "2024-06-01 to 2024-06-05" in output
        assert "museums, cafes, architecture" in output
        
        # Check assumptions
        assert "Assuming mid-range accommodation" in output
        assert "Assuming public transport" in output
        
        # Check research sections
        assert "Eiffel Tower" in output
        assert "Buy museum pass for savings" in output
        assert "Paris is known for its art" in output
        
        # Check itinerary formatting
        assert "Day 1 - 2024-06-01" in output
        assert "9:00 AM" in output
        assert "Visit Eiffel Tower" in output
        assert "Champ de Mars" in output
        assert "Book tickets online to skip lines" in output
        
        # Check budget breakdown
        assert "$750.00" in output  # accommodation
        assert "$200.00" in output  # transportation
        assert "$300.00" in output  # activities
        assert "$500.00" in output  # meals
        assert "$1750.00" in output  # total
        assert "$3000.00" in output  # budget
        assert "within budget" in output
    
    def test_minimal_state_formatting(self, minimal_state):
        """Test formatting with minimal state data."""
        output = format_travel_plan_cli(minimal_state)
        
        # Should still have all sections
        assert "DESTINATION" in output
        assert "DESTINATION RESEARCH" in output
        assert "ITINERARY" in output
        assert "BUDGET BREAKDOWN" in output
        
        # Check basic info
        assert "Tokyo" in output
        assert "3 days" in output
        
        # Should handle empty lists gracefully
        assert output.count("•") == 0  # No bullet points for empty lists
    
    def test_over_budget_formatting(self, over_budget_state):
        """Test formatting when trip exceeds budget."""
        output = format_travel_plan_cli(over_budget_state)
        
        # Check budget comparison
        assert "$3000.00" in output  # total cost
        assert "$2000.00" in output  # budget
        assert "exceeds budget" in output
        
        # Check recommendations
        assert "Budget Recommendations:" in output
        assert "Consider 3-star hotels" in output
        assert "Use public transport" in output
    
    def test_itinerary_without_dates(self):
        """Test itinerary formatting when dates are not available."""
        state = TravelState(
            user_request="Trip to Rome",
            destination="Rome",
            duration_days=4,
            preferences=[],
            assumptions=[],
            attractions=[],
            travel_tips=[],
            cultural_info="",
            practical_advice="",
            itinerary=[
                {
                    "day_number": 1,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Visit Colosseum",
                            "location": "Colosseum",
                            "notes": ""
                        }
                    ]
                }
            ],
            accommodation_cost=0.0,
            transportation_cost=0.0,
            activity_cost=0.0,
            meal_cost=0.0,
            total_cost=0.0,
            budget_feasible=True
        )
        
        output = format_travel_plan_cli(state)
        
        # Should show day number without date
        assert "Day 1" in output
        assert "Visit Colosseum" in output
    
    def test_separators_and_structure(self, complete_state):
        """Test that output uses proper separators for readability."""
        output = format_travel_plan_cli(complete_state)
        
        # Check for separator lines
        assert "-" * 60 in output
        assert "~" * 40 in output
        assert "=" * 60 in output


class TestFormatTravelPlanWeb:
    """Tests for web/markdown formatting function."""
    
    def test_complete_state_markdown(self, complete_state):
        """Test markdown formatting with complete state data."""
        output = format_travel_plan_web(complete_state)
        
        # Check markdown headers
        assert "## 🌍 Destination" in output
        assert "## 📚 Destination Research" in output
        assert "## 📅 Itinerary" in output
        assert "## 💰 Budget Breakdown" in output
        
        # Check markdown formatting
        assert "**Location:**" in output
        assert "**Duration:**" in output
        assert "**Preferences:**" in output
        
        # Check subsections
        assert "### Top Attractions" in output
        assert "### Travel Tips" in output
        assert "### Cultural Information" in output
        assert "### Practical Advice" in output
        
        # Check itinerary day headers
        assert "### Day 1 - 2024-06-01" in output
        assert "### Day 2 - 2024-06-02" in output
        
        # Check activity formatting
        assert "**9:00 AM** - Visit Eiffel Tower" in output
        assert "*Location:* Champ de Mars" in output
        assert "*Notes:* Book tickets online to skip lines" in output
        
        # Check budget formatting
        assert "- **Accommodation:** $750.00" in output
        assert "### Total Estimated Cost: $1750.00" in output
        assert "✅ **Trip is within budget!**" in output
        
        # Check horizontal rules
        assert "---" in output
    
    def test_minimal_state_markdown(self, minimal_state):
        """Test markdown formatting with minimal state data."""
        output = format_travel_plan_web(minimal_state)
        
        # Should have all main sections
        assert "## 🌍 Destination" in output
        assert "## 📚 Destination Research" in output
        assert "## 📅 Itinerary" in output
        assert "## 💰 Budget Breakdown" in output
        
        # Check basic info
        assert "Tokyo" in output
        assert "3 days" in output
    
    def test_over_budget_markdown(self, over_budget_state):
        """Test markdown formatting when trip exceeds budget."""
        output = format_travel_plan_web(over_budget_state)
        
        # Check budget warning
        assert "⚠️ **Trip exceeds budget**" in output
        
        # Check recommendations section
        assert "### Budget Recommendations" in output
        assert "- Consider 3-star hotels" in output
    
    def test_itinerary_without_dates_markdown(self):
        """Test markdown itinerary formatting without dates."""
        state = TravelState(
            user_request="Trip to Barcelona",
            destination="Barcelona",
            duration_days=3,
            preferences=[],
            assumptions=[],
            attractions=[],
            travel_tips=[],
            cultural_info="",
            practical_advice="",
            itinerary=[
                {
                    "day_number": 1,
                    "activities": [
                        {
                            "time": "11:00 AM",
                            "activity": "Visit Sagrada Familia",
                            "location": "Barcelona",
                            "notes": "Book tickets in advance"
                        }
                    ]
                }
            ],
            accommodation_cost=0.0,
            transportation_cost=0.0,
            activity_cost=0.0,
            meal_cost=0.0,
            total_cost=0.0,
            budget_feasible=True
        )
        
        output = format_travel_plan_web(state)
        
        # Should show day number without date
        assert "### Day 1" in output
        assert "**11:00 AM** - Visit Sagrada Familia" in output
    
    def test_markdown_list_formatting(self, complete_state):
        """Test that lists use proper markdown bullet points."""
        output = format_travel_plan_web(complete_state)
        
        # Check for markdown list items
        assert "- Eiffel Tower" in output
        assert "- Buy museum pass for savings" in output
        assert "- Assuming mid-range accommodation" in output
    
    def test_no_budget_recommendations_when_within_budget(self, complete_state):
        """Test that recommendations section is omitted when within budget."""
        output = format_travel_plan_web(complete_state)
        
        # Should not have recommendations section
        assert "### Budget Recommendations" not in output


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_activities_list(self):
        """Test handling of day with empty activities list."""
        state = TravelState(
            user_request="Test",
            destination="Test City",
            duration_days=1,
            preferences=[],
            assumptions=[],
            attractions=[],
            travel_tips=[],
            cultural_info="",
            practical_advice="",
            itinerary=[
                {
                    "day_number": 1,
                    "date": "2024-01-01",
                    "activities": []
                }
            ],
            accommodation_cost=0.0,
            transportation_cost=0.0,
            activity_cost=0.0,
            meal_cost=0.0,
            total_cost=0.0,
            budget_feasible=True
        )
        
        cli_output = format_travel_plan_cli(state)
        web_output = format_travel_plan_web(state)
        
        # Should handle gracefully without errors
        assert "Day 1" in cli_output
        assert "Day 1" in web_output
    
    def test_missing_optional_activity_fields(self):
        """Test handling of activities with missing optional fields."""
        state = TravelState(
            user_request="Test",
            destination="Test City",
            duration_days=1,
            preferences=[],
            assumptions=[],
            attractions=[],
            travel_tips=[],
            cultural_info="",
            practical_advice="",
            itinerary=[
                {
                    "day_number": 1,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Morning walk"
                            # Missing location and notes
                        }
                    ]
                }
            ],
            accommodation_cost=0.0,
            transportation_cost=0.0,
            activity_cost=0.0,
            meal_cost=0.0,
            total_cost=0.0,
            budget_feasible=True
        )
        
        cli_output = format_travel_plan_cli(state)
        web_output = format_travel_plan_web(state)
        
        # Should handle missing fields gracefully
        assert "Morning walk" in cli_output
        assert "Morning walk" in web_output
    
    def test_none_budget_values(self):
        """Test handling when budget values are None."""
        state = TravelState(
            user_request="Test",
            destination="Test City",
            duration_days=1,
            preferences=[],
            assumptions=[],
            attractions=[],
            travel_tips=[],
            cultural_info="",
            practical_advice="",
            itinerary=[],
            budget_feasible=True
        )
        
        cli_output = format_travel_plan_cli(state)
        web_output = format_travel_plan_web(state)
        
        # Should not crash, should handle None values
        assert "BUDGET BREAKDOWN" in cli_output
        assert "## 💰 Budget Breakdown" in web_output
