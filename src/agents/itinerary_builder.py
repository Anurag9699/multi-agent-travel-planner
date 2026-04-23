"""
Itinerary Builder Agent Module

This agent creates detailed day-by-day travel schedules based on destination
research, user preferences, and trip duration. It generates realistic itineraries
with proper timing, incorporating attractions from research data and organizing
activities thematically for longer trips.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7
"""

import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage

from state import TravelState
from llm_integration import create_llm, call_llm_with_retry


def itinerary_builder_agent(state: TravelState) -> TravelState:
    """
    Builds day-by-day itinerary incorporating research and preferences.
    
    This agent creates a detailed travel schedule with activities for each day
    of the trip. It references attractions from the research agent, incorporates
    user preferences, and provides realistic timing that accounts for travel time,
    meals, and rest. For trips longer than 7 days, activities are organized into
    logical thematic groupings.
    
    Each day includes:
        - day_number: Sequential day number (1, 2, 3, ...)
        - date: ISO format date if start_date available, otherwise null
        - activities: List of activity objects with time, activity, location, notes
    
    Each activity includes:
        - time: Time of day (e.g., "9:00 AM", "2:00 PM")
        - activity: Description of the activity
        - location: Specific location or venue
        - notes: Additional practical information
    
    Args:
        state: TravelState containing:
            - destination (str): Required
            - duration_days (int): Required
            - attractions (List[str]): From research agent
            - preferences (List[str]): User preferences
            - start_date (Optional[str]): For date calculation
    
    Returns:
        Updated TravelState with:
            - itinerary (List[Dict]): List of day objects with activities
    
    Raises:
        Exception: If LLM call fails or parsing fails
    
    **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7**
    """
    destination = state.get("destination", "")
    duration_days = state.get("duration_days", 7)
    attractions = state.get("attractions", [])
    preferences = state.get("preferences", [])
    travel_tips = state.get("travel_tips", [])
    start_date = state.get("start_date")
    
    # Create LLM instance
    llm = create_llm()
    
    # Construct prompt for itinerary building
    system_prompt = """You are a travel itinerary planning assistant that creates detailed day-by-day schedules.

Create a comprehensive itinerary with the following requirements:

1. Generate exactly the specified number of days
2. For each day, include 3-5 activities with realistic timing
3. Account for travel time between locations, meals, and rest periods
4. Incorporate attractions from the provided list when relevant
5. Align activities with user preferences when provided
6. Provide practical notes for each activity (e.g., "Book tickets in advance", "Closed on Mondays")
7. For trips longer than 7 days, organize activities into thematic groupings (e.g., "Historical Sites", "Nature & Outdoors")

Each day must have this structure:
{
    "day_number": integer (1, 2, 3, ...),
    "date": string in ISO format (YYYY-MM-DD) if start_date provided, otherwise null,
    "activities": [
        {
            "time": string (e.g., "9:00 AM", "2:00 PM"),
            "activity": string (description of what to do),
            "location": string (specific venue or area),
            "notes": string (practical tips or information)
        }
    ]
}

Return ONLY a valid JSON object with a single key "itinerary" containing an array of day objects. Do not include any other text."""

    # Build context for the prompt
    attractions_text = "\n".join([f"- {attr}" for attr in attractions]) if attractions else "No specific attractions provided"
    preferences_text = ", ".join(preferences) if preferences else "No specific preferences"
    tips_text = "\n".join([f"- {tip}" for tip in travel_tips]) if travel_tips else "No specific tips"
    
    human_prompt = f"""Create a {duration_days}-day itinerary for {destination}.

Available attractions:
{attractions_text}

User preferences: {preferences_text}

Travel tips to consider:
{tips_text}

Start date: {start_date if start_date else "Not specified"}

Generate the complete itinerary and return as JSON."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    
    # Call LLM with retry logic
    response = call_llm_with_retry(llm, messages)
    
    # Parse JSON response
    response_text = response.content.strip()
    
    # Remove markdown code blocks if present
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])
        if response_text.startswith("json"):
            response_text = response_text[4:].strip()
    
    itinerary_data = json.loads(response_text)
    
    # Update state with itinerary
    state["itinerary"] = itinerary_data.get("itinerary", [])
    
    return state
