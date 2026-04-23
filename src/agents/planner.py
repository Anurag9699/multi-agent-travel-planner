"""
Planner Agent Module

This agent extracts structured travel parameters from natural language input.
It uses the LLM to parse user requests and extract destination, dates, duration,
budget, and preferences. When information is missing or ambiguous, it makes
reasonable assumptions and documents them.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6
"""

import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage

from state import TravelState
from llm_integration import create_llm, call_llm_with_retry


def planner_agent(state: TravelState) -> TravelState:
    """
    Extracts travel parameters from natural language user request.
    
    This agent analyzes the user_request field and extracts structured
    travel parameters including destination, dates, duration, budget,
    and preferences. It uses the LLM with structured output parsing
    to ensure reliable extraction.
    
    When information is not explicitly provided, the agent makes
    reasonable assumptions (e.g., 7 days if duration not specified)
    and documents all assumptions in the assumptions field.
    
    Args:
        state: TravelState containing 'user_request' field
    
    Returns:
        Updated TravelState with extracted parameters:
            - destination (str): Destination name
            - start_date (Optional[str]): ISO format start date
            - end_date (Optional[str]): ISO format end date
            - duration_days (int): Trip duration (default 7)
            - budget (Optional[float]): Budget in dollars
            - preferences (List[str]): User preferences
            - assumptions (List[str]): Documented assumptions
    
    Raises:
        Exception: If LLM call fails or parsing fails
    
    **Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5, 1.6**
    """
    user_request = state.get("user_request", "")
    
    # Create LLM instance
    llm = create_llm()
    
    # Construct prompt for parameter extraction
    system_prompt = """You are a travel planning assistant that extracts structured information from natural language travel requests.

Extract the following information from the user's travel request:
1. destination: The place they want to visit (required)
2. start_date: Start date in ISO format (YYYY-MM-DD) if mentioned, otherwise null
3. end_date: End date in ISO format (YYYY-MM-DD) if mentioned, otherwise null
4. duration_days: Number of days for the trip (default to 7 if not specified)
5. budget: Budget amount in dollars if mentioned, otherwise null
6. preferences: List of preferences (e.g., "museums", "hiking", "food", "beaches")
7. assumptions: List of assumptions you made when information was missing or ambiguous

Return ONLY a valid JSON object with these exact keys. Do not include any other text."""

    human_prompt = f"""Travel request: {user_request}

Extract the travel parameters and return as JSON."""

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
    
    extracted_data = json.loads(response_text)
    
    # Update state with extracted parameters
    state["destination"] = extracted_data.get("destination", "")
    state["start_date"] = extracted_data.get("start_date")
    state["end_date"] = extracted_data.get("end_date")
    state["duration_days"] = extracted_data.get("duration_days", 7)
    state["budget"] = extracted_data.get("budget")
    state["preferences"] = extracted_data.get("preferences", [])
    state["assumptions"] = extracted_data.get("assumptions", [])
    
    return state
