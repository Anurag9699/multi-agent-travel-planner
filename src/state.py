"""
Travel State Module

This module defines the shared state structure that flows through all agents
in the Multi-Agent Travel Planner workflow. The TravelState TypedDict allows
incremental population of fields as agents execute sequentially.

Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.7
"""

from typing import TypedDict, Optional, List, Dict, Any


class TravelState(TypedDict, total=False):
    """
    Shared state object that flows through the agent workflow.
    
    Uses total=False to allow agents to incrementally populate fields.
    Each agent reads from and writes to this state, building upon the
    work of previous agents.
    
    Attributes:
        user_request: Natural language travel request from user
        
        destination: Extracted destination name
        start_date: ISO format start date (optional)
        end_date: ISO format end date (optional)
        duration_days: Trip duration in days
        budget: Budget constraint in dollars (optional)
        preferences: List of user preferences (e.g., "museums", "hiking")
        assumptions: List of assumptions made by Planner Agent
        
        attractions: List of destination attractions
        travel_tips: List of practical travel tips
        cultural_info: Cultural information paragraph
        practical_advice: Practical advice (transportation, safety, customs)
        
        itinerary: List of day objects with activities
        
        accommodation_cost: Estimated accommodation cost
        transportation_cost: Estimated transportation cost
        activity_cost: Estimated activity cost
        meal_cost: Estimated meal cost
        total_cost: Total estimated cost
        budget_feasible: Whether trip fits within budget
        budget_recommendations: Budget adjustment recommendations (optional)
        
        error: Error message if agent execution fails (optional)
        error_agent: Name of agent that encountered error (optional)
    """
    
    # Input field (Requirement 6.1)
    user_request: str
    
    # Planner Agent output fields (Requirement 6.2)
    destination: str
    start_date: Optional[str]
    end_date: Optional[str]
    duration_days: int
    budget: Optional[float]
    preferences: List[str]
    assumptions: List[str]
    
    # Research Agent output fields (Requirement 6.3)
    attractions: List[str]
    travel_tips: List[str]
    cultural_info: str
    practical_advice: str
    
    # Itinerary Builder output fields (Requirement 6.4)
    itinerary: List[Dict[str, Any]]
    
    # Budget Estimator output fields (Requirement 6.5)
    accommodation_cost: float
    transportation_cost: float
    activity_cost: float
    meal_cost: float
    total_cost: float
    budget_feasible: bool
    budget_recommendations: Optional[List[str]]
    
    # Error handling fields (Requirement 6.7)
    error: Optional[str]
    error_agent: Optional[str]
