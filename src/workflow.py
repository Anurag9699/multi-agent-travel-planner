"""
Workflow Module

This module orchestrates the four specialized agents using LangGraph's StateGraph.
It defines the sequential execution order (Planner → Research → Itinerary Builder
→ Budget Estimator) and handles errors gracefully by wrapping each agent with
error handling logic.

The workflow ensures that errors are captured in the state and the workflow
continues to completion, allowing the user to see partial results and understand
where failures occurred.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 6.6, 11.1, 11.2
"""

from typing import Callable
from langgraph.graph import StateGraph, END

from state import TravelState
from agents import (
    planner_agent,
    research_agent,
    itinerary_builder_agent,
    budget_estimator_agent
)


def safe_agent_execution(agent_func: Callable, agent_name: str) -> Callable:
    """
    Wraps agent execution with error handling.
    
    This wrapper catches any exceptions raised during agent execution and
    captures them in the state's error fields. This allows the workflow to
    continue to completion even when individual agents fail, providing
    visibility into which agent failed and why.
    
    Args:
        agent_func: The agent function to wrap
        agent_name: Human-readable name of the agent for error reporting
    
    Returns:
        Wrapped agent function that handles errors gracefully
    
    Error Handling:
        - Catches all exceptions during agent execution
        - Sets state["error"] to the error message
        - Sets state["error_agent"] to the agent name
        - Returns the modified state to allow workflow continuation
    
    **Validates: Requirements 6.6, 11.1, 11.2**
    """
    def wrapped(state: TravelState) -> TravelState:
        try:
            return agent_func(state)
        except Exception as e:
            state["error"] = str(e)
            state["error_agent"] = agent_name
            return state
    return wrapped


def create_workflow() -> StateGraph:
    """
    Creates the LangGraph workflow with sequential agent execution.
    
    This function constructs a StateGraph that orchestrates the four
    specialized agents in a fixed sequential order:
        1. Planner Agent - Extracts travel parameters
        2. Research Agent - Gathers destination information
        3. Itinerary Builder Agent - Creates day-by-day schedule
        4. Budget Estimator Agent - Calculates costs and feasibility
    
    Each agent is wrapped with error handling to ensure graceful failure
    and workflow continuation. The workflow uses the TravelState TypedDict
    as the shared state object that flows through all agents.
    
    Returns:
        Compiled StateGraph ready for execution via invoke()
    
    Usage:
        >>> workflow = create_workflow()
        >>> initial_state = {"user_request": "I want to visit Paris for 5 days"}
        >>> final_state = workflow.invoke(initial_state)
        >>> print(final_state["destination"])
        'Paris'
    
    Workflow Structure:
        START → planner → research → itinerary → budget → END
    
    Error Handling:
        - Each agent wrapped with safe_agent_execution()
        - Errors captured in state["error"] and state["error_agent"]
        - Workflow continues to END even if agents fail
        - Allows partial results and clear error reporting
    
    **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.6**
    """
    # Create StateGraph with TravelState type
    workflow = StateGraph(TravelState)
    
    # Wrap each agent with error handling
    safe_planner = safe_agent_execution(planner_agent, "Planner")
    safe_research = safe_agent_execution(research_agent, "Research")
    safe_itinerary = safe_agent_execution(itinerary_builder_agent, "Itinerary Builder")
    safe_budget = safe_agent_execution(budget_estimator_agent, "Budget Estimator")
    
    # Add agent nodes to the workflow
    workflow.add_node("planner", safe_planner)
    workflow.add_node("research", safe_research)
    workflow.add_node("itinerary", safe_itinerary)
    workflow.add_node("budget", safe_budget)
    
    # Set entry point to planner agent
    workflow.set_entry_point("planner")
    
    # Define sequential edges: planner → research → itinerary → budget → END
    workflow.add_edge("planner", "research")
    workflow.add_edge("research", "itinerary")
    workflow.add_edge("itinerary", "budget")
    workflow.add_edge("budget", END)
    
    # Compile and return the workflow
    return workflow.compile()
