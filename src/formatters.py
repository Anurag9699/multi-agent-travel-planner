"""
Formatters Module

This module provides formatting functions to convert TravelState into
user-friendly output for both CLI and web interfaces.

Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6
"""

from typing import Dict, Any, List
from state import TravelState


def format_travel_plan_cli(state: TravelState) -> str:
    """
    Format travel plan for CLI output with plain text formatting.
    
    Uses clear separators and structure for readability in terminal output.
    
    Args:
        state: Complete TravelState with all agent outputs
    
    Returns:
        Formatted plain text travel plan
    
    Requirements: 12.1, 12.2, 12.3, 12.4, 12.6
    """
    lines = []
    
    # Destination and dates section (Requirement 12.1)
    lines.append("DESTINATION")
    lines.append("-" * 60)
    lines.append(f"Location: {state.get('destination', 'N/A')}")
    lines.append(f"Duration: {state.get('duration_days', 'N/A')} days")
    
    if state.get('start_date') and state.get('end_date'):
        lines.append(f"Dates: {state['start_date']} to {state['end_date']}")
    
    if state.get('preferences'):
        lines.append(f"Preferences: {', '.join(state['preferences'])}")
    
    if state.get('assumptions'):
        lines.append(f"\nAssumptions made:")
        for assumption in state['assumptions']:
            lines.append(f"  • {assumption}")
    
    lines.append("")
    
    # Research section (Requirement 12.4)
    lines.append("DESTINATION RESEARCH")
    lines.append("-" * 60)
    
    if state.get('attractions'):
        lines.append("\nTop Attractions:")
        for attraction in state['attractions']:
            lines.append(f"  • {attraction}")
    
    if state.get('travel_tips'):
        lines.append("\nTravel Tips:")
        for tip in state['travel_tips']:
            lines.append(f"  • {tip}")
    
    if state.get('cultural_info'):
        lines.append("\nCultural Information:")
        lines.append(f"  {state['cultural_info']}")
    
    if state.get('practical_advice'):
        lines.append("\nPractical Advice:")
        lines.append(f"  {state['practical_advice']}")
    
    lines.append("")
    
    # Itinerary section (Requirement 12.2)
    lines.append("ITINERARY")
    lines.append("-" * 60)
    
    if state.get('itinerary'):
        for day in state['itinerary']:
            day_num = day.get('day_number', '?')
            date = day.get('date', '')
            
            # Format day header with number and date
            if date:
                lines.append(f"\nDay {day_num} - {date}")
            else:
                lines.append(f"\nDay {day_num}")
            lines.append("~" * 40)
            
            # Format activities
            if day.get('activities'):
                for activity in day['activities']:
                    time = activity.get('time', '')
                    activity_name = activity.get('activity', '')
                    location = activity.get('location', '')
                    notes = activity.get('notes', '')
                    
                    lines.append(f"\n{time}")
                    lines.append(f"  Activity: {activity_name}")
                    if location:
                        lines.append(f"  Location: {location}")
                    if notes:
                        lines.append(f"  Notes: {notes}")
    
    lines.append("")
    
    # Budget section (Requirement 12.3)
    lines.append("BUDGET BREAKDOWN")
    lines.append("-" * 60)
    
    if state.get('accommodation_cost') is not None:
        lines.append(f"Accommodation: ${state['accommodation_cost']:.2f}")
    if state.get('transportation_cost') is not None:
        lines.append(f"Transportation: ${state['transportation_cost']:.2f}")
    if state.get('activity_cost') is not None:
        lines.append(f"Activities: ${state['activity_cost']:.2f}")
    if state.get('meal_cost') is not None:
        lines.append(f"Meals: ${state['meal_cost']:.2f}")
    
    if state.get('total_cost') is not None:
        lines.append("-" * 40)
        lines.append(f"TOTAL ESTIMATED COST: ${state['total_cost']:.2f}")
    
    if state.get('budget') is not None:
        lines.append(f"Your Budget: ${state['budget']:.2f}")
        
        if state.get('budget_feasible') is not None:
            if state['budget_feasible']:
                lines.append("✓ Trip is within budget!")
            else:
                lines.append("✗ Trip exceeds budget")
    
    if state.get('budget_recommendations'):
        lines.append("\nBudget Recommendations:")
        for rec in state['budget_recommendations']:
            lines.append(f"  • {rec}")
    
    lines.append("")
    lines.append("=" * 60)
    
    return "\n".join(lines)


def format_travel_plan_web(state: TravelState) -> str:
    """
    Format travel plan for web output with markdown formatting.
    
    Uses markdown headers, lists, and formatting for rich display
    in Streamlit interface.
    
    Args:
        state: Complete TravelState with all agent outputs
    
    Returns:
        Formatted markdown travel plan
    
    Requirements: 12.1, 12.2, 12.3, 12.4, 12.5
    """
    lines = []
    
    # Destination and dates section (Requirement 12.1)
    lines.append("## 🌍 Destination")
    lines.append("")
    lines.append(f"**Location:** {state.get('destination', 'N/A')}")
    lines.append(f"**Duration:** {state.get('duration_days', 'N/A')} days")
    
    if state.get('start_date') and state.get('end_date'):
        lines.append(f"**Dates:** {state['start_date']} to {state['end_date']}")
    
    if state.get('preferences'):
        lines.append(f"**Preferences:** {', '.join(state['preferences'])}")
    
    if state.get('assumptions'):
        lines.append("")
        lines.append("**Assumptions made:**")
        for assumption in state['assumptions']:
            lines.append(f"- {assumption}")
    
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Research section (Requirement 12.4)
    lines.append("## 📚 Destination Research")
    lines.append("")
    
    if state.get('attractions'):
        lines.append("### Top Attractions")
        for attraction in state['attractions']:
            lines.append(f"- {attraction}")
        lines.append("")
    
    if state.get('travel_tips'):
        lines.append("### Travel Tips")
        for tip in state['travel_tips']:
            lines.append(f"- {tip}")
        lines.append("")
    
    if state.get('cultural_info'):
        lines.append("### Cultural Information")
        lines.append(state['cultural_info'])
        lines.append("")
    
    if state.get('practical_advice'):
        lines.append("### Practical Advice")
        lines.append(state['practical_advice'])
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # Itinerary section (Requirement 12.2)
    lines.append("## 📅 Itinerary")
    lines.append("")
    
    if state.get('itinerary'):
        for day in state['itinerary']:
            day_num = day.get('day_number', '?')
            date = day.get('date', '')
            
            # Format day header with number and date
            if date:
                lines.append(f"### Day {day_num} - {date}")
            else:
                lines.append(f"### Day {day_num}")
            lines.append("")
            
            # Format activities
            if day.get('activities'):
                for activity in day['activities']:
                    time = activity.get('time', '')
                    activity_name = activity.get('activity', '')
                    location = activity.get('location', '')
                    notes = activity.get('notes', '')
                    
                    lines.append(f"**{time}** - {activity_name}")
                    if location:
                        lines.append(f"  - *Location:* {location}")
                    if notes:
                        lines.append(f"  - *Notes:* {notes}")
                    lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # Budget section (Requirement 12.3)
    lines.append("## 💰 Budget Breakdown")
    lines.append("")
    
    if state.get('accommodation_cost') is not None:
        lines.append(f"- **Accommodation:** ${state['accommodation_cost']:.2f}")
    if state.get('transportation_cost') is not None:
        lines.append(f"- **Transportation:** ${state['transportation_cost']:.2f}")
    if state.get('activity_cost') is not None:
        lines.append(f"- **Activities:** ${state['activity_cost']:.2f}")
    if state.get('meal_cost') is not None:
        lines.append(f"- **Meals:** ${state['meal_cost']:.2f}")
    
    lines.append("")
    
    if state.get('total_cost') is not None:
        lines.append(f"### Total Estimated Cost: ${state['total_cost']:.2f}")
    
    if state.get('budget') is not None:
        lines.append(f"**Your Budget:** ${state['budget']:.2f}")
        lines.append("")
        
        if state.get('budget_feasible') is not None:
            if state['budget_feasible']:
                lines.append("✅ **Trip is within budget!**")
            else:
                lines.append("⚠️ **Trip exceeds budget**")
    
    if state.get('budget_recommendations'):
        lines.append("")
        lines.append("### Budget Recommendations")
        for rec in state['budget_recommendations']:
            lines.append(f"- {rec}")
    
    lines.append("")
    
    return "\n".join(lines)
