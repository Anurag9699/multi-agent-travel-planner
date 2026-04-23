"""
Budget Estimator Agent Module

This agent calculates comprehensive cost estimates for the travel plan and
assesses budget feasibility. It estimates costs for accommodation, transportation,
activities, and meals, then compares the total to the user's budget constraint
if provided. When costs exceed budget, it generates specific recommendations
for budget adjustments.

Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8
"""

import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage

from state import TravelState
from llm_integration import create_llm, call_llm_with_retry


def budget_estimator_agent(state: TravelState) -> TravelState:
    """
    Estimates costs and compares to budget constraints.
    
    This agent calculates cost estimates for all aspects of the trip using
    the LLM's knowledge of typical costs for the destination. It breaks down
    costs into categories (accommodation, transportation, activities, meals),
    calculates the total, and compares it to the user's budget if provided.
    
    When the estimated cost exceeds the budget, the agent generates specific,
    actionable recommendations for reducing costs (e.g., "Consider hostels
    instead of hotels", "Use public transportation instead of taxis").
    
    Cost categories:
        - accommodation_cost: Per night average × duration
        - transportation_cost: Flights + local transport
        - activity_cost: Based on itinerary activities
        - meal_cost: Per day average × duration
        - total_cost: Sum of all categories
    
    Args:
        state: TravelState containing:
            - destination (str): Required
            - duration_days (int): Required
            - itinerary (List[Dict]): From itinerary builder
            - budget (Optional[float]): User budget constraint
    
    Returns:
        Updated TravelState with:
            - accommodation_cost (float): Estimated accommodation cost
            - transportation_cost (float): Estimated transportation cost
            - activity_cost (float): Estimated activity cost
            - meal_cost (float): Estimated meal cost
            - total_cost (float): Total estimated cost
            - budget_feasible (bool): Whether trip fits within budget
            - budget_recommendations (Optional[List[str]]): Recommendations if over budget
    
    Raises:
        Exception: If LLM call fails or parsing fails
    
    **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8**
    """
    destination = state.get("destination", "")
    duration_days = state.get("duration_days", 7)
    itinerary = state.get("itinerary", [])
    budget = state.get("budget")
    
    # Create LLM instance
    llm = create_llm()
    
    # Construct prompt for budget estimation
    system_prompt = """You are a travel budget estimation assistant that calculates realistic cost estimates.

Estimate costs for the trip in the following categories:

1. accommodation_cost: Total accommodation cost (per night average × number of nights)
   - Consider mid-range hotels/accommodations typical for the destination
   - Provide the TOTAL cost for all nights, not per night

2. transportation_cost: Total transportation cost including:
   - Round-trip flights or other long-distance transport to destination
   - Local transportation (metro, buses, taxis, rideshares)
   - Provide the TOTAL cost for all transportation

3. activity_cost: Total cost for activities and attractions based on the itinerary
   - Include entrance fees, tours, tickets
   - Provide the TOTAL cost for all activities

4. meal_cost: Total meal cost (per day average × duration)
   - Consider typical restaurant prices for the destination
   - Include breakfast, lunch, dinner, and occasional snacks/drinks
   - Provide the TOTAL cost for all meals

5. total_cost: Sum of all the above categories

6. budget_feasible: Boolean indicating if total_cost is within the user's budget
   - If no budget provided, set to true
   - If budget provided, compare total_cost to budget

7. budget_recommendations: List of 3-5 specific recommendations if over budget
   - Only include if budget_feasible is false
   - Provide actionable suggestions (e.g., "Stay in hostels instead of hotels to save $500")
   - Include estimated savings for each recommendation
   - Set to null if budget_feasible is true

Use your knowledge of typical costs for the destination. Be realistic but not overly conservative.

Return ONLY a valid JSON object with these exact keys. All cost values must be numbers (floats). Do not include any other text."""

    # Build context for the prompt
    itinerary_summary = []
    for day in itinerary:
        day_num = day.get("day_number", 0)
        activities = day.get("activities", [])
        activity_names = [act.get("activity", "") for act in activities]
        itinerary_summary.append(f"Day {day_num}: {', '.join(activity_names)}")
    
    itinerary_text = "\n".join(itinerary_summary) if itinerary_summary else "No detailed itinerary provided"
    budget_text = f"${budget:.2f}" if budget else "No budget specified"
    
    human_prompt = f"""Estimate costs for this trip:

Destination: {destination}
Duration: {duration_days} days
User budget: {budget_text}

Itinerary:
{itinerary_text}

Calculate all cost estimates and return as JSON."""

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
    
    budget_data = json.loads(response_text)
    
    # Update state with budget analysis
    state["accommodation_cost"] = float(budget_data.get("accommodation_cost", 0))
    state["transportation_cost"] = float(budget_data.get("transportation_cost", 0))
    state["activity_cost"] = float(budget_data.get("activity_cost", 0))
    state["meal_cost"] = float(budget_data.get("meal_cost", 0))
    state["total_cost"] = float(budget_data.get("total_cost", 0))
    state["budget_feasible"] = bool(budget_data.get("budget_feasible", True))
    state["budget_recommendations"] = budget_data.get("budget_recommendations")
    
    return state
