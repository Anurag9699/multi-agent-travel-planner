"""
Research Agent Module

This agent gathers comprehensive destination information using the LLM's
knowledge base. It researches attractions, travel tips, cultural information,
and practical advice for the specified destination.

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6
"""

import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage

from state import TravelState
from llm_integration import create_llm, call_llm_with_retry


def research_agent(state: TravelState) -> TravelState:
    """
    Researches destination and gathers comprehensive travel information.
    
    This agent uses the LLM's knowledge base to gather information about
    the destination including top attractions, local travel tips, cultural
    information, and practical advice. For unknown destinations, it provides
    general travel guidance.
    
    Args:
        state: TravelState containing 'destination' field
    
    Returns:
        Updated TravelState with research data:
            - attractions (List[str]): List of 5-10 top attractions
            - travel_tips (List[str]): Practical travel tips
            - cultural_info (str): Cultural information paragraph
            - practical_advice (str): Transportation, safety, customs advice
    
    Raises:
        Exception: If LLM call fails or parsing fails
    
    **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**
    """
    destination = state.get("destination", "")
    
    # Create LLM instance
    llm = create_llm()
    
    # Construct prompt for destination research
    system_prompt = """You are a travel research assistant that provides comprehensive destination information.

Research the destination and provide:
1. attractions: List of 5-10 top attractions/things to do (must be a list of strings)
2. travel_tips: List of practical local travel tips (must be a list of strings)
3. cultural_info: A paragraph about cultural aspects, customs, and etiquette (must be a string)
4. practical_advice: A paragraph covering transportation options, safety considerations, and customs/visa requirements (must be a string)

If the destination is unknown or you have limited information, provide general travel guidance and mention that specific information may be limited.

Return ONLY a valid JSON object with these exact keys. Do not include any other text."""

    human_prompt = f"""Research this destination: {destination}

Provide comprehensive travel information and return as JSON."""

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
    
    research_data = json.loads(response_text)
    
    # Update state with research data
    state["attractions"] = research_data.get("attractions", [])
    state["travel_tips"] = research_data.get("travel_tips", [])
    state["cultural_info"] = research_data.get("cultural_info", "")
    state["practical_advice"] = research_data.get("practical_advice", "")
    
    return state
