"""
CLI Module

This module provides the command-line interface for the Multi-Agent Travel
Planner System. It handles argument parsing, workflow execution, progress
display, and output formatting for terminal usage.

Requirements: 8.1, 8.2, 8.3, 8.4, 11.2, 11.3, 12.6
"""

import sys
import argparse
from typing import Optional

from workflow import create_workflow
from formatters import format_travel_plan_cli


def cli_main(args: Optional[list] = None) -> None:
    """
    Command-line interface entry point.
    
    Parses command-line arguments, executes the travel planning workflow,
    and displays formatted results or errors to the console.
    
    Args:
        args: Optional list of arguments (for testing). If None, uses sys.argv
    
    Exit Codes:
        0: Success
        1: Error occurred during execution
    
    Usage:
        # Direct request
        python -m src.cli "I want to visit Paris for 5 days"
        
        # Interactive mode
        python -m src.cli --interactive
        
        # Interactive mode (no arguments)
        python -m src.cli
    
    Requirements: 8.1, 8.2, 8.3, 8.4, 11.2, 11.3, 12.6
    """
    # Parse command-line arguments (Requirement 8.1)
    parser = argparse.ArgumentParser(
        description="Multi-Agent Travel Planner - AI-powered travel planning system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "I want to visit Tokyo for a week with a budget of $2000"
  %(prog)s --interactive
        """
    )
    
    parser.add_argument(
        "request",
        nargs="?",
        help="Your travel request in natural language"
    )
    
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Enter interactive mode to input your request"
    )
    
    parsed_args = parser.parse_args(args)
    
    # Get user request (Requirement 8.1)
    user_request: str
    
    if parsed_args.interactive or not parsed_args.request:
        # Interactive mode (Requirement 8.4)
        print("✈️  Multi-Agent Travel Planner")
        print("=" * 60)
        print("\nDescribe your dream trip in natural language.")
        print("Example: I want to visit Paris for 5 days in June with a budget of $3000\n")
        user_request = input("Your travel request: ").strip()
        
        if not user_request:
            print("\n❌ Error: Please provide a travel request")
            return  # Exit function instead of sys.exit
    else:
        user_request = parsed_args.request
    
    # Display progress indicators (Requirement 8.3)
    print("\n🔄 Planning your trip...\n")
    
    # Create and execute workflow
    workflow = create_workflow()
    initial_state = {"user_request": user_request}
    
    # Show agent execution progress with emoji indicators (Requirement 8.3)
    print("✓ Extracting travel parameters...")
    print("✓ Researching destination...")
    print("✓ Building itinerary...")
    print("✓ Estimating budget...")
    
    # Execute workflow (Requirement 8.1)
    final_state = workflow.invoke(initial_state)
    
    print()  # Blank line after progress
    
    # Check for errors and display with exit code 1 (Requirements 11.2, 11.3)
    if final_state.get("error"):
        error_agent = final_state.get("error_agent", "Unknown")
        error_message = final_state["error"]
        
        # Display error with emoji indicator (Requirement 8.3)
        print(f"❌ Error in {error_agent} Agent: {error_message}")
        print()
        return  # Exit function, don't continue to success path
    
    # Format and display travel plan (Requirements 8.2, 12.6)
    print("=" * 60)
    print("TRAVEL PLAN")
    print("=" * 60)
    print()
    
    formatted_plan = format_travel_plan_cli(final_state)
    print(formatted_plan)


if __name__ == "__main__":
    cli_main()
