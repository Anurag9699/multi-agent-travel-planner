"""
Unit tests for Itinerary Builder Agent

Tests the itinerary builder agent's ability to create day-by-day schedules,
incorporate research data and preferences, provide realistic timing, and
organize activities thematically for longer trips.
"""

import pytest
from unittest.mock import Mock, patch
from langchain_core.messages import AIMessage

from src.agents.itinerary_builder import itinerary_builder_agent
from src.state import TravelState


class TestItineraryBuilderAgent:
    """Test suite for itinerary_builder_agent function."""
    
    def test_create_basic_itinerary(self):
        """Test creation of basic day-by-day itinerary."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": "2024-06-01",
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Visit Eiffel Tower",
                            "location": "Champ de Mars",
                            "notes": "Book tickets online to skip the line"
                        },
                        {
                            "time": "2:00 PM",
                            "activity": "Lunch at local bistro",
                            "location": "Le Marais district",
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
                            "activity": "Louvre Museum",
                            "location": "Rue de Rivoli",
                            "notes": "Closed on Tuesdays"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Paris",
                "duration_days": 2,
                "start_date": "2024-06-01",
                "attractions": ["Eiffel Tower", "Louvre Museum"],
                "preferences": ["museums", "food"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert "itinerary" in result
            assert len(result["itinerary"]) == 2
            assert result["itinerary"][0]["day_number"] == 1
            assert result["itinerary"][0]["date"] == "2024-06-01"
            assert len(result["itinerary"][0]["activities"]) == 2
    
    def test_incorporate_attractions_from_research(self):
        """Test that itinerary incorporates attractions from research agent."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Visit Senso-ji Temple",
                            "location": "Asakusa",
                            "notes": "Tokyo's oldest temple"
                        },
                        {
                            "time": "2:00 PM",
                            "activity": "Explore Shibuya Crossing",
                            "location": "Shibuya",
                            "notes": "Busiest intersection in the world"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Tokyo",
                "duration_days": 1,
                "attractions": ["Senso-ji Temple", "Shibuya Crossing", "Tokyo Tower"],
                "preferences": ["culture"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            # Check that activities reference attractions from research
            activities = result["itinerary"][0]["activities"]
            activity_text = " ".join([a["activity"] for a in activities])
            assert "Senso-ji" in activity_text or "Shibuya" in activity_text
    
    def test_incorporate_user_preferences(self):
        """Test that itinerary aligns with user preferences."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Hiking in Central Park",
                            "location": "Central Park",
                            "notes": "Bring comfortable shoes"
                        },
                        {
                            "time": "3:00 PM",
                            "activity": "Visit Natural History Museum",
                            "location": "Upper West Side",
                            "notes": "Great for nature enthusiasts"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "New York",
                "duration_days": 1,
                "attractions": ["Central Park", "Natural History Museum"],
                "preferences": ["nature", "hiking", "outdoors"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert len(result["itinerary"]) == 1
            assert len(result["itinerary"][0]["activities"]) >= 1
    
    def test_activity_structure_complete(self):
        """Test that each activity has all required fields."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Visit Sagrada Familia",
                            "location": "Eixample district",
                            "notes": "Book tickets 2-3 months in advance"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Barcelona",
                "duration_days": 1,
                "attractions": ["Sagrada Familia"],
                "preferences": ["architecture"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            activity = result["itinerary"][0]["activities"][0]
            assert "time" in activity
            assert "activity" in activity
            assert "location" in activity
            assert "notes" in activity
    
    def test_correct_number_of_days(self):
        """Test that itinerary generates correct number of days."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {"day_number": 1, "date": null, "activities": [{"time": "9:00 AM", "activity": "Day 1", "location": "Location 1", "notes": "Notes"}]},
                {"day_number": 2, "date": null, "activities": [{"time": "9:00 AM", "activity": "Day 2", "location": "Location 2", "notes": "Notes"}]},
                {"day_number": 3, "date": null, "activities": [{"time": "9:00 AM", "activity": "Day 3", "location": "Location 3", "notes": "Notes"}]},
                {"day_number": 4, "date": null, "activities": [{"time": "9:00 AM", "activity": "Day 4", "location": "Location 4", "notes": "Notes"}]},
                {"day_number": 5, "date": null, "activities": [{"time": "9:00 AM", "activity": "Day 5", "location": "Location 5", "notes": "Notes"}]}
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Rome",
                "duration_days": 5,
                "attractions": ["Colosseum", "Vatican"],
                "preferences": ["history"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert len(result["itinerary"]) == 5
            assert result["itinerary"][0]["day_number"] == 1
            assert result["itinerary"][4]["day_number"] == 5
    
    def test_handle_no_start_date(self):
        """Test that itinerary works without start_date (dates are null)."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "City tour",
                            "location": "Downtown",
                            "notes": "Walking tour"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Berlin",
                "duration_days": 1,
                "attractions": ["Brandenburg Gate"],
                "preferences": [],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert result["itinerary"][0]["date"] is None
    
    def test_handle_markdown_code_blocks(self):
        """Test that markdown code blocks in LLM response are handled."""
        mock_response = AIMessage(content="""```json
{
    "itinerary": [
        {
            "day_number": 1,
            "date": "2024-07-01",
            "activities": [
                {
                    "time": "9:00 AM",
                    "activity": "Visit Tower of London",
                    "location": "Tower Hill",
                    "notes": "Arrive early to avoid crowds"
                }
            ]
        }
    ]
}
```""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "London",
                "duration_days": 1,
                "start_date": "2024-07-01",
                "attractions": ["Tower of London"],
                "preferences": ["history"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert len(result["itinerary"]) == 1
            assert result["itinerary"][0]["date"] == "2024-07-01"
    
    def test_multiple_activities_per_day(self):
        """Test that each day includes multiple activities."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "9:00 AM",
                            "activity": "Morning activity",
                            "location": "Location A",
                            "notes": "Note A"
                        },
                        {
                            "time": "12:00 PM",
                            "activity": "Lunch",
                            "location": "Location B",
                            "notes": "Note B"
                        },
                        {
                            "time": "3:00 PM",
                            "activity": "Afternoon activity",
                            "location": "Location C",
                            "notes": "Note C"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Amsterdam",
                "duration_days": 1,
                "attractions": ["Anne Frank House", "Van Gogh Museum"],
                "preferences": ["museums"],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert len(result["itinerary"][0]["activities"]) >= 3
    
    def test_empty_attractions_list(self):
        """Test handling when no attractions are provided."""
        mock_response = AIMessage(content="""{
            "itinerary": [
                {
                    "day_number": 1,
                    "date": null,
                    "activities": [
                        {
                            "time": "10:00 AM",
                            "activity": "Explore city center",
                            "location": "Downtown",
                            "notes": "General sightseeing"
                        }
                    ]
                }
            ]
        }""")
        
        with patch('src.agents.itinerary_builder.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Prague",
                "duration_days": 1,
                "attractions": [],
                "preferences": [],
                "travel_tips": []
            }
            
            result = itinerary_builder_agent(state)
            
            assert "itinerary" in result
            assert len(result["itinerary"]) == 1
