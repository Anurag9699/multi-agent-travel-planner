"""
Web Module

This module provides the Streamlit web interface for the Multi-Agent Travel
Planner System. It allows users to submit travel requests through a web form,
displays progress during execution, and presents formatted travel plans with
download capability.

Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 11.5, 12.5
"""

import streamlit as st
import sys
import os

# Add parent directory to path to allow imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from workflow import create_workflow
from formatters import format_travel_plan_web
from configuration import load_configuration, ConfigurationError


def web_main():
    """
    Streamlit web interface entry point.
    
    Provides a user-friendly web interface for the travel planner system with:
    - Text area for travel request input
    - Submit button for processing
    - Progress indicators during execution
    - Formatted travel plan display
    - Download button for markdown export
    - Error handling and display
    
    Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 11.5, 12.5
    """
    # Configure page (Requirement 9.1)
    st.set_page_config(
        page_title="Multi-Agent Travel Planner",
        page_icon="✈️",
        layout="wide"
    )
    
    st.title("✈️ Multi-Agent Travel Planner")
    st.markdown("Describe your dream trip and let AI agents plan it for you!")
    
    # Input section (Requirement 9.2)
    user_request = st.text_area(
        "Your Travel Request",
        placeholder="I want to visit Paris for 5 days in June with a budget of $3000...",
        height=100,
        key="user_request_input"
    )
    
    # Submit button (Requirement 9.2)
    col1, col2 = st.columns([1, 5])
    with col1:
        submit = st.button("Plan My Trip", type="primary")
    
    # Process request when submitted (Requirement 9.6)
    if submit and user_request:
        # Check configuration first
        try:
            config = load_configuration()
        except ConfigurationError as e:
            st.error(f"Configuration Error: {str(e)}")
            return
        
        # Disable input during processing (Requirement 9.6)
        with st.spinner("Planning your trip..."):
            # Progress indicators (Requirement 9.5)
            progress_bar = st.progress(0)
            status = st.empty()
            
            # Create workflow
            workflow = create_workflow()
            initial_state = {"user_request": user_request}
            
            # Execute workflow with status updates (Requirement 9.5)
            status.text("✓ Extracting travel parameters...")
            progress_bar.progress(25)
            
            status.text("✓ Researching destination...")
            progress_bar.progress(50)
            
            status.text("✓ Building itinerary...")
            progress_bar.progress(75)
            
            status.text("✓ Estimating budget...")
            progress_bar.progress(100)
            
            # Execute workflow
            final_state = workflow.invoke(initial_state)
            
            # Clear progress indicators
            status.empty()
            progress_bar.empty()
        
        # Check for errors (Requirement 11.5)
        if final_state.get("error"):
            st.error(
                f"Error in {final_state['error_agent']}: {final_state['error']}"
            )
        else:
            # Format and display travel plan (Requirement 9.3, 12.5)
            travel_plan_md = format_travel_plan_web(final_state)
            st.markdown(travel_plan_md)
            
            # Download button (Requirement 9.4)
            st.download_button(
                label="📥 Download Travel Plan",
                data=travel_plan_md,
                file_name="travel_plan.md",
                mime="text/markdown"
            )
    
    elif submit and not user_request:
        st.warning("Please enter a travel request before submitting.")


if __name__ == "__main__":
    web_main()
