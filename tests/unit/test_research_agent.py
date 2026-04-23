"""
Unit tests for Research Agent

Tests the research agent's ability to gather destination information,
provide travel tips, cultural information, and practical advice.
"""

import pytest
from unittest.mock import Mock, patch
from langchain_core.messages import AIMessage

from src.agents.research import research_agent
from src.state import TravelState


class TestResearchAgent:
    """Test suite for research_agent function."""
    
    def test_gather_complete_destination_information(self):
        """Test gathering complete information for a well-known destination."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Eiffel Tower",
                "Louvre Museum",
                "Notre-Dame Cathedral",
                "Arc de Triomphe",
                "Sacré-Cœur Basilica",
                "Champs-Élysées",
                "Versailles Palace"
            ],
            "travel_tips": [
                "Buy museum tickets online to skip lines",
                "Use the Metro for efficient transportation",
                "Learn basic French phrases",
                "Validate your Metro ticket before boarding"
            ],
            "cultural_info": "Paris is known for its rich cultural heritage, art, fashion, and cuisine. The French value politeness and formality in interactions. It's customary to greet shopkeepers with 'Bonjour' when entering stores. Dining is an important social activity, and meals are typically leisurely affairs.",
            "practical_advice": "Paris has an excellent public transportation system including Metro, buses, and RER trains. The city is generally safe, but be aware of pickpockets in tourist areas. US citizens don't need a visa for stays under 90 days. Tipping is not mandatory as service is included in bills, but rounding up is appreciated."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Paris"
            }
            
            result = research_agent(state)
            
            assert len(result["attractions"]) >= 5
            assert "Eiffel Tower" in result["attractions"]
            assert "Louvre Museum" in result["attractions"]
            assert len(result["travel_tips"]) >= 3
            assert "Metro" in result["travel_tips"][1]
            assert len(result["cultural_info"]) > 0
            assert "cultural" in result["cultural_info"].lower()
            assert len(result["practical_advice"]) > 0
            assert "transportation" in result["practical_advice"].lower()
    
    def test_attractions_list_format(self):
        """Test that attractions are returned as a list of strings."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Tokyo Tower",
                "Senso-ji Temple",
                "Meiji Shrine",
                "Shibuya Crossing",
                "Tsukiji Outer Market",
                "Imperial Palace",
                "Akihabara District",
                "Ueno Park"
            ],
            "travel_tips": [
                "Get a Suica or Pasmo card for transportation",
                "Remove shoes when entering homes and some restaurants"
            ],
            "cultural_info": "Japan has a rich cultural tradition emphasizing respect, harmony, and attention to detail.",
            "practical_advice": "Tokyo has an extensive train and subway system. The city is very safe with low crime rates."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Tokyo"
            }
            
            result = research_agent(state)
            
            assert isinstance(result["attractions"], list)
            assert all(isinstance(item, str) for item in result["attractions"])
            assert len(result["attractions"]) >= 5
    
    def test_travel_tips_list_format(self):
        """Test that travel tips are returned as a list of strings."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Sagrada Familia",
                "Park Güell",
                "La Rambla",
                "Gothic Quarter",
                "Casa Batlló"
            ],
            "travel_tips": [
                "Book Sagrada Familia tickets weeks in advance",
                "Avoid eating on La Rambla - overpriced tourist traps",
                "Siesta time is 2-5 PM, many shops close",
                "Pickpockets are common in tourist areas"
            ],
            "cultural_info": "Barcelona blends Catalan culture with Spanish influences. The city is known for its modernist architecture, particularly Gaudí's works.",
            "practical_advice": "The Metro is efficient and affordable. Barcelona is generally safe but watch for pickpockets. EU citizens don't need a visa."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Barcelona"
            }
            
            result = research_agent(state)
            
            assert isinstance(result["travel_tips"], list)
            assert all(isinstance(item, str) for item in result["travel_tips"])
            assert len(result["travel_tips"]) >= 3
    
    def test_cultural_info_string_format(self):
        """Test that cultural info is returned as a string paragraph."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Colosseum",
                "Vatican Museums",
                "Trevi Fountain",
                "Roman Forum",
                "Pantheon"
            ],
            "travel_tips": [
                "Dress modestly for religious sites",
                "Validate train tickets before boarding"
            ],
            "cultural_info": "Rome is steeped in history spanning over 2,500 years. Italian culture values family, food, and tradition. Romans are passionate about their city's heritage and take pride in their cuisine. Meal times are social occasions, and it's common to linger over coffee or wine.",
            "practical_advice": "Rome has buses, trams, and metro lines. The city center is walkable. Be cautious of scams near tourist attractions. US citizens don't need a visa for short stays."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Rome"
            }
            
            result = research_agent(state)
            
            assert isinstance(result["cultural_info"], str)
            assert len(result["cultural_info"]) > 50
            assert "culture" in result["cultural_info"].lower() or "tradition" in result["cultural_info"].lower()
    
    def test_practical_advice_covers_key_topics(self):
        """Test that practical advice covers transportation, safety, and customs."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Times Square",
                "Central Park",
                "Statue of Liberty",
                "Empire State Building",
                "Brooklyn Bridge"
            ],
            "travel_tips": [
                "Use the subway - it's faster than taxis",
                "Walk in Manhattan - blocks are short"
            ],
            "cultural_info": "New York is a melting pot of cultures with diverse neighborhoods and cuisines.",
            "practical_advice": "NYC has an extensive subway system running 24/7. The city is generally safe but stay aware in crowded areas. Taxis and rideshares are abundant. No visa needed for US citizens. Tipping 15-20% is expected in restaurants."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "New York"
            }
            
            result = research_agent(state)
            
            practical = result["practical_advice"].lower()
            assert isinstance(result["practical_advice"], str)
            assert len(result["practical_advice"]) > 50
            # Should mention at least one of these key topics
            assert any(keyword in practical for keyword in ["transport", "subway", "safe", "visa", "tip"])
    
    def test_handle_unknown_destination(self):
        """Test handling of unknown or obscure destinations with general guidance."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Local markets",
                "Historical sites",
                "Natural landmarks",
                "Cultural centers",
                "Local restaurants"
            ],
            "travel_tips": [
                "Research local customs before traveling",
                "Learn basic phrases in the local language",
                "Keep copies of important documents",
                "Stay aware of your surroundings"
            ],
            "cultural_info": "Specific cultural information for this destination may be limited. It's recommended to research local customs, dress codes, and social norms before your visit. Respect local traditions and be mindful of cultural differences.",
            "practical_advice": "Research transportation options in advance. Check visa requirements for your nationality. Ensure you have appropriate travel insurance. Be aware of local safety conditions and follow travel advisories from your government."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Obscure Town"
            }
            
            result = research_agent(state)
            
            assert len(result["attractions"]) >= 5
            assert len(result["travel_tips"]) >= 3
            assert len(result["cultural_info"]) > 0
            assert len(result["practical_advice"]) > 0
    
    def test_handle_markdown_code_blocks(self):
        """Test that markdown code blocks in LLM response are handled."""
        mock_response = AIMessage(content="""```json
{
    "attractions": [
        "Brandenburg Gate",
        "Berlin Wall Memorial",
        "Reichstag Building",
        "Museum Island",
        "Checkpoint Charlie"
    ],
    "travel_tips": [
        "Get a Berlin WelcomeCard for transport and discounts",
        "Many museums are closed on Mondays"
    ],
    "cultural_info": "Berlin is known for its vibrant arts scene, history, and multicultural atmosphere.",
    "practical_advice": "Berlin has excellent public transport including U-Bahn and S-Bahn. The city is safe and bike-friendly."
}
```""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Berlin"
            }
            
            result = research_agent(state)
            
            assert "Brandenburg Gate" in result["attractions"]
            assert len(result["travel_tips"]) >= 2
            assert "Berlin" in result["cultural_info"]
    
    def test_minimum_attractions_count(self):
        """Test that at least 5 attractions are provided."""
        mock_response = AIMessage(content="""{
            "attractions": [
                "Attraction 1",
                "Attraction 2",
                "Attraction 3",
                "Attraction 4",
                "Attraction 5",
                "Attraction 6"
            ],
            "travel_tips": ["Tip 1", "Tip 2"],
            "cultural_info": "Cultural information here.",
            "practical_advice": "Practical advice here."
        }""")
        
        with patch('src.agents.research.create_llm') as mock_create_llm:
            mock_llm = Mock()
            mock_llm.invoke.return_value = mock_response
            mock_create_llm.return_value = mock_llm
            
            state: TravelState = {
                "destination": "Test City"
            }
            
            result = research_agent(state)
            
            assert len(result["attractions"]) >= 5
            assert len(result["attractions"]) <= 10
