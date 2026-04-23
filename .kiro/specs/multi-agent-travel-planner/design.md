# Design Document: Multi-Agent Travel Planner System

## Overview

The Multi-Agent Travel Planner System is a collaborative AI application that transforms natural language travel requests into comprehensive travel plans. The system employs a sequential multi-agent architecture where four specialized agents work together through a LangGraph-orchestrated workflow.

### Core Architecture Principles

- **Sequential Agent Execution**: Agents execute in a fixed order (Planner → Research → Itinerary Builder → Budget Estimator), with each agent building upon the work of previous agents
- **Shared State Pattern**: All agents read from and write to a common TypedDict-based state object that flows through the workflow
- **LLM-Powered Reasoning**: Each agent uses the Groq API (llama-3.3-70b-versatile) for natural language understanding and generation
- **Dual Interface Support**: The system provides both CLI and web-based (Streamlit) interfaces with identical functionality
- **Fail-Fast Error Handling**: Configuration and API errors are detected early and propagated with clear error messages

### Technology Stack

- **Orchestration**: LangGraph (StateGraph for workflow definition)
- **LLM Integration**: LangChain + Groq API
- **Model**: llama-3.3-70b-versatile
- **State Management**: Python TypedDict
- **CLI Interface**: Python argparse + standard I/O
- **Web Interface**: Streamlit
- **Configuration**: python-dotenv for environment variable management

## Architecture

### System Context Diagram

```mermaid
graph TB
    User[User] -->|Natural Language Request| Interface[Interface Layer]
    Interface -->|CLI Mode| CLI[CLI Interface]
    Interface -->|Web Mode| Web[Streamlit Web UI]
    
    CLI --> Orchestrator[Workflow Orchestrator]
    Web --> Orchestrator
    
    Orchestrator --> Planner[Planner Agent]
    Orchestrator --> Research[Research Agent]
    Orchestrator --> Itinerary[Itinerary Builder Agent]
    Orchestrator --> Budget[Budget Estimator Agent]
    
    Planner --> LLM[Groq API<br/>llama-3.3-70b-versatile]
    Research --> LLM
    Itinerary --> LLM
    Budget --> LLM
    
    Orchestrator -->|Travel Plan| Interface
    Interface -->|Formatted Output| User
```

### Component Architecture

```mermaid
graph LR
    subgraph "Interface Layer"
        CLI[CLI Module]
        Web[Streamlit Module]
    end
    
    subgraph "Orchestration Layer"
        Graph[LangGraph StateGraph]
        State[Travel State<br/>TypedDict]
    end
    
    subgraph "Agent Layer"
        P[Planner Agent]
        R[Research Agent]
        I[Itinerary Builder Agent]
        B[Budget Estimator Agent]
    end
    
    subgraph "Integration Layer"
        LLM[LangChain LLM Wrapper]
        Config[Configuration Manager]
    end
    
    CLI --> Graph
    Web --> Graph
    Graph --> State
    State --> P
    State --> R
    State --> I
    State --> B
    P --> LLM
    R --> LLM
    I --> LLM
    B --> LLM
    LLM --> Config
```

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant Graph as LangGraph
    participant State as Travel State
    participant P as Planner Agent
    participant R as Research Agent
    participant I as Itinerary Builder
    participant B as Budget Estimator
    participant LLM as Groq API
    
    User->>Interface: Submit travel request
    Interface->>Graph: Initialize workflow
    Graph->>State: Create initial state
    
    Graph->>P: Execute with state
    P->>LLM: Extract parameters
    LLM-->>P: Structured data
    P->>State: Update with parameters
    
    Graph->>R: Execute with state
    R->>LLM: Research destination
    LLM-->>R: Destination info
    R->>State: Update with research
    
    Graph->>I: Execute with state
    I->>LLM: Build itinerary
    LLM-->>I: Day-by-day plan
    I->>State: Update with itinerary
    
    Graph->>B: Execute with state
    B->>LLM: Estimate costs
    LLM-->>B: Budget breakdown
    B->>State: Update with budget
    
    Graph-->>Interface: Return final state
    Interface-->>User: Display travel plan
```

## Components and Interfaces

### 1. Travel State (Shared State)

The Travel State is the central data structure that flows through the entire workflow. It uses Python's TypedDict for type safety and clear contracts between agents.

**Type Definition:**

```python
from typing import TypedDict, Optional, List, Dict

class TravelState(TypedDict, total=False):
    # Input
    user_request: str
    
    # Planner Agent outputs
    destination: str
    start_date: Optional[str]
    end_date: Optional[str]
    duration_days: int
    budget: Optional[float]
    preferences: List[str]
    assumptions: List[str]
    
    # Research Agent outputs
    attractions: List[str]
    travel_tips: List[str]
    cultural_info: str
    practical_advice: str
    
    # Itinerary Builder outputs
    itinerary: List[Dict[str, any]]  # List of day objects
    
    # Budget Estimator outputs
    accommodation_cost: float
    transportation_cost: float
    activity_cost: float
    meal_cost: float
    total_cost: float
    budget_feasible: bool
    budget_recommendations: Optional[List[str]]
    
    # Error handling
    error: Optional[str]
    error_agent: Optional[str]
```

**Design Rationale:**
- `total=False` allows agents to incrementally populate fields
- Optional fields support scenarios where information is unavailable
- Structured lists and dicts enable rich data representation
- Error fields support graceful failure handling

### 2. Planner Agent

**Responsibility:** Extract structured travel parameters from natural language input

**Interface:**

```python
def planner_agent(state: TravelState) -> TravelState:
    """
    Extracts travel parameters from user request.
    
    Args:
        state: Must contain 'user_request'
    
    Returns:
        Updated state with: destination, start_date, end_date, 
        duration_days, budget, preferences, assumptions
    """
```

**Implementation Approach:**
- Use LangChain's structured output parsing to extract fields
- Prompt engineering to handle ambiguous inputs
- Default assumptions for missing information (e.g., 7 days if duration not specified)
- Document all assumptions in the `assumptions` field

**Prompt Structure:**
```
Extract travel parameters from this request: {user_request}

Required fields:
- destination: string
- duration_days: integer (default 7 if not specified)
- start_date: ISO date or null
- end_date: ISO date or null
- budget: float or null
- preferences: list of strings
- assumptions: list of assumptions made

Return as JSON.
```

### 3. Research Agent

**Responsibility:** Gather comprehensive destination information

**Interface:**

```python
def research_agent(state: TravelState) -> TravelState:
    """
    Researches destination and gathers travel information.
    
    Args:
        state: Must contain 'destination'
    
    Returns:
        Updated state with: attractions, travel_tips, 
        cultural_info, practical_advice
    """
```

**Implementation Approach:**
- Use LLM's knowledge base for destination information
- Structure output into categorized sections
- Provide general guidance if specific destination info unavailable
- Focus on actionable, practical information

**Prompt Structure:**
```
Research this destination: {destination}

Provide:
1. Top attractions (list of 5-10)
2. Local travel tips (list of practical advice)
3. Cultural information (paragraph)
4. Practical advice (transportation, safety, customs)

Return as JSON.
```

### 4. Itinerary Builder Agent

**Responsibility:** Create detailed day-by-day travel schedule

**Interface:**

```python
def itinerary_builder_agent(state: TravelState) -> TravelState:
    """
    Builds day-by-day itinerary incorporating research and preferences.
    
    Args:
        state: Must contain 'destination', 'duration_days', 
               'attractions', 'preferences'
    
    Returns:
        Updated state with: itinerary (list of day objects)
    """
```

**Day Object Structure:**
```python
{
    "day_number": int,
    "date": str,  # ISO format if start_date available
    "activities": [
        {
            "time": str,  # e.g., "9:00 AM"
            "activity": str,
            "location": str,
            "notes": str
        }
    ]
}
```

**Implementation Approach:**
- Reference attractions from research agent output
- Incorporate user preferences into activity selection
- Provide realistic timing (account for travel time, meals, rest)
- For trips >7 days, group activities thematically (e.g., "Historical Sites Week")

**Prompt Structure:**
```
Create a {duration_days}-day itinerary for {destination}.

Available attractions: {attractions}
User preferences: {preferences}
Travel tips: {travel_tips}

For each day, provide:
- Day number and date
- 3-5 activities with timing
- Location and practical notes

Return as JSON array of day objects.
```

### 5. Budget Estimator Agent

**Responsibility:** Calculate cost estimates and assess budget feasibility

**Interface:**

```python
def budget_estimator_agent(state: TravelState) -> TravelState:
    """
    Estimates costs and compares to budget constraints.
    
    Args:
        state: Must contain 'destination', 'duration_days', 'itinerary'
               Optional: 'budget'
    
    Returns:
        Updated state with: accommodation_cost, transportation_cost,
        activity_cost, meal_cost, total_cost, budget_feasible,
        budget_recommendations
    """
```

**Implementation Approach:**
- Use LLM knowledge of typical costs for destination
- Break down costs by category
- Compare total to user budget if provided
- Provide specific recommendations if over budget (e.g., "Consider hostels instead of hotels")

**Prompt Structure:**
```
Estimate costs for this trip:
Destination: {destination}
Duration: {duration_days} days
Itinerary: {itinerary}
User budget: {budget}

Provide estimates for:
- Accommodation (per night average)
- Transportation (flights, local transport)
- Activities (based on itinerary)
- Meals (per day average)

Calculate total and compare to budget: {budget}
If over budget, provide 3-5 specific recommendations.

Return as JSON.
```

### 6. Workflow Orchestrator (LangGraph)

**Responsibility:** Execute agents in sequence and manage state flow

**Implementation:**

```python
from langgraph.graph import StateGraph, END

def create_workflow() -> StateGraph:
    """
    Creates the LangGraph workflow with sequential agent execution.
    """
    workflow = StateGraph(TravelState)
    
    # Add agent nodes
    workflow.add_node("planner", planner_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("itinerary", itinerary_builder_agent)
    workflow.add_node("budget", budget_estimator_agent)
    
    # Define sequential edges
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "research")
    workflow.add_edge("research", "itinerary")
    workflow.add_edge("itinerary", "budget")
    workflow.add_edge("budget", END)
    
    return workflow.compile()
```

**Error Handling in Workflow:**
- Each agent wraps execution in try-except
- On error, agent sets `state["error"]` and `state["error_agent"]`
- Workflow continues to END (doesn't short-circuit)
- Interface layer checks for errors and displays appropriately

### 7. CLI Interface

**Responsibility:** Provide command-line interaction

**Implementation:**

```python
def cli_main():
    """
    Command-line interface entry point.
    """
    parser = argparse.ArgumentParser(
        description="Multi-Agent Travel Planner"
    )
    parser.add_argument(
        "request",
        nargs="?",
        help="Travel request (or use interactive mode)"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Interactive mode"
    )
    
    args = parser.parse_args()
    
    # Get user request
    if args.interactive or not args.request:
        print("Enter your travel request:")
        user_request = input("> ")
    else:
        user_request = args.request
    
    # Execute workflow
    print("\n🔄 Planning your trip...\n")
    workflow = create_workflow()
    initial_state = {"user_request": user_request}
    
    print("✓ Extracting travel parameters...")
    print("✓ Researching destination...")
    print("✓ Building itinerary...")
    print("✓ Estimating budget...")
    
    final_state = workflow.invoke(initial_state)
    
    # Display results
    if final_state.get("error"):
        print(f"\n❌ Error in {final_state['error_agent']}: {final_state['error']}")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("TRAVEL PLAN")
    print("="*60)
    print(format_travel_plan_cli(final_state))
```

**Output Format:**
- Clear section headers with separators
- Plain text formatting
- Progress indicators during execution
- Error messages with emoji indicators

### 8. Web Interface (Streamlit)

**Responsibility:** Provide web-based interaction

**Implementation:**

```python
import streamlit as st

def web_main():
    """
    Streamlit web interface entry point.
    """
    st.set_page_config(
        page_title="Multi-Agent Travel Planner",
        page_icon="✈️",
        layout="wide"
    )
    
    st.title("✈️ Multi-Agent Travel Planner")
    st.markdown("Describe your dream trip and let AI agents plan it for you!")
    
    # Input section
    user_request = st.text_area(
        "Your Travel Request",
        placeholder="I want to visit Paris for 5 days in June with a budget of $3000...",
        height=100
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        submit = st.button("Plan My Trip", type="primary")
    
    if submit and user_request:
        # Disable input during processing
        with st.spinner("Planning your trip..."):
            # Progress indicators
            progress_bar = st.progress(0)
            status = st.empty()
            
            workflow = create_workflow()
            initial_state = {"user_request": user_request}
            
            status.text("✓ Extracting travel parameters...")
            progress_bar.progress(25)
            
            status.text("✓ Researching destination...")
            progress_bar.progress(50)
            
            status.text("✓ Building itinerary...")
            progress_bar.progress(75)
            
            status.text("✓ Estimating budget...")
            progress_bar.progress(100)
            
            final_state = workflow.invoke(initial_state)
            status.empty()
            progress_bar.empty()
        
        # Display results
        if final_state.get("error"):
            st.error(f"Error in {final_state['error_agent']}: {final_state['error']}")
        else:
            # Format and display
            travel_plan_md = format_travel_plan_web(final_state)
            st.markdown(travel_plan_md)
            
            # Download button
            st.download_button(
                label="Download Travel Plan",
                data=travel_plan_md,
                file_name="travel_plan.md",
                mime="text/markdown"
            )
```

**Features:**
- Text area for request input
- Progress bar and status updates
- Markdown-formatted output
- Download button for travel plan
- Error display with Streamlit error component

### 9. Configuration Manager

**Responsibility:** Load and validate configuration

**Implementation:**

```python
import os
from dotenv import load_dotenv

class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass

def load_configuration():
    """
    Loads configuration from environment variables.
    
    Returns:
        dict: Configuration dictionary
    
    Raises:
        ConfigurationError: If required configuration is missing
    """
    load_dotenv()
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ConfigurationError(
            "GROQ_API_KEY environment variable is not set. "
            "Please set it in your .env file or environment."
        )
    
    config = {
        "groq_api_key": api_key,
        "model_name": os.getenv("MODEL_NAME", "llama-3.3-70b-versatile"),
        "temperature": float(os.getenv("TEMPERATURE", "0.7")),
        "max_tokens": int(os.getenv("MAX_TOKENS", "2000"))
    }
    
    return config
```

**Environment Variables:**
- `GROQ_API_KEY` (required): Groq API authentication key
- `MODEL_NAME` (optional): LLM model identifier (default: llama-3.3-70b-versatile)
- `TEMPERATURE` (optional): LLM temperature (default: 0.7)
- `MAX_TOKENS` (optional): Maximum tokens per response (default: 2000)

### 10. LLM Integration Layer

**Responsibility:** Wrap LangChain LLM calls with error handling

**Implementation:**

```python
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage

def create_llm(config: dict) -> ChatGroq:
    """
    Creates configured LLM instance.
    """
    return ChatGroq(
        groq_api_key=config["groq_api_key"],
        model_name=config["model_name"],
        temperature=config["temperature"],
        max_tokens=config["max_tokens"]
    )

def call_llm_with_retry(llm: ChatGroq, messages: list, max_retries: int = 3):
    """
    Calls LLM with retry logic.
    
    Args:
        llm: ChatGroq instance
        messages: List of message objects
        max_retries: Maximum retry attempts
    
    Returns:
        LLM response
    
    Raises:
        Exception: If all retries fail
    """
    for attempt in range(max_retries):
        try:
            response = llm.invoke(messages)
            return response
        except Exception as e:
            if attempt == max_retries - 1:
                raise Exception(f"LLM call failed after {max_retries} attempts: {str(e)}")
            time.sleep(2 ** attempt)  # Exponential backoff
```

## Data Models

### Input Model

```python
class UserRequest:
    """
    Raw user input for travel planning.
    """
    text: str  # Natural language travel request
```

### Output Model

```python
class TravelPlan:
    """
    Complete travel plan output.
    """
    destination: str
    duration: int
    dates: Optional[tuple[str, str]]
    
    itinerary: List[DayPlan]
    research: DestinationResearch
    budget: BudgetBreakdown
    
    assumptions: List[str]

class DayPlan:
    day_number: int
    date: Optional[str]
    activities: List[Activity]

class Activity:
    time: str
    activity: str
    location: str
    notes: str

class DestinationResearch:
    attractions: List[str]
    travel_tips: List[str]
    cultural_info: str
    practical_advice: str

class BudgetBreakdown:
    accommodation: float
    transportation: float
    activities: float
    meals: float
    total: float
    feasible: bool
    recommendations: Optional[List[str]]
```

## Error Handling

### Error Categories

1. **Configuration Errors**
   - Missing GROQ_API_KEY
   - Invalid environment variable values
   - Action: Fail fast with clear message

2. **LLM Provider Errors**
   - API connection failures
   - Authentication errors
   - Rate limiting
   - Action: Retry with exponential backoff, then fail with provider error details

3. **Agent Execution Errors**
   - Parsing failures
   - Invalid state transitions
   - Action: Capture in state, continue workflow, display error to user

4. **Input Validation Errors**
   - Empty user request
   - Action: Prompt user for valid input

### Error Handling Strategy

```python
def safe_agent_execution(agent_func, agent_name):
    """
    Wraps agent execution with error handling.
    """
    def wrapped(state: TravelState) -> TravelState:
        try:
            return agent_func(state)
        except Exception as e:
            state["error"] = str(e)
            state["error_agent"] = agent_name
            return state
    return wrapped

# Apply to all agents
planner_agent = safe_agent_execution(planner_agent_impl, "Planner")
research_agent = safe_agent_execution(research_agent_impl, "Research")
itinerary_builder_agent = safe_agent_execution(itinerary_builder_impl, "Itinerary Builder")
budget_estimator_agent = safe_agent_execution(budget_estimator_impl, "Budget Estimator")
```

### Error Messages

All error messages follow this format:
```
Error in [Agent Name]: [Specific error description]

[Actionable guidance for user]
```

Examples:
- "Error in Configuration: GROQ_API_KEY environment variable is not set. Please add it to your .env file."
- "Error in Research Agent: Unable to connect to Groq API. Please check your internet connection and try again."
- "Error in Planner Agent: Could not parse travel request. Please provide destination and duration."

## Testing Strategy

### Why Property-Based Testing Does NOT Apply

This system is primarily composed of:
1. **Workflow orchestration** - Sequential agent execution with state passing
2. **External API calls** - LLM provider interactions
3. **UI rendering** - CLI and web interface display
4. **Configuration management** - Environment variable loading

None of these components involve pure functions with universal properties that benefit from property-based testing. The system's correctness depends on:
- Proper integration between components
- Correct API usage
- Appropriate error handling
- UI behavior

### Recommended Testing Approach

#### 1. Unit Tests (Example-Based)

Test individual components with specific examples:

**Planner Agent Tests:**
- Test extraction of complete travel parameters
- Test handling of missing information (defaults and assumptions)
- Test ambiguous input handling
- Example: "I want to visit Tokyo" → should default to 7 days, document assumption

**Research Agent Tests:**
- Test research output structure
- Test handling of unknown destinations
- Example: Valid destination → returns attractions, tips, cultural info

**Itinerary Builder Tests:**
- Test day-by-day structure generation
- Test activity timing logic
- Test preference incorporation
- Example: 3-day trip → generates exactly 3 day objects

**Budget Estimator Tests:**
- Test cost calculation logic
- Test budget comparison
- Test recommendation generation
- Example: Total cost > budget → generates recommendations

**Configuration Tests:**
- Test missing API key detection
- Test default value application
- Test .env file loading

**Formatter Tests:**
- Test CLI output formatting
- Test web markdown formatting
- Example: State object → properly formatted text

#### 2. Integration Tests

Test agent interactions and workflow execution:

**Workflow Integration:**
- Test complete workflow execution with mock LLM
- Test state passing between agents
- Test error propagation through workflow
- Example: Mock LLM responses → verify each agent receives correct state

**LLM Integration:**
- Test actual Groq API calls (with test API key)
- Test retry logic
- Test error handling for API failures
- Example: Invalid API key → returns configuration error

**Interface Integration:**
- Test CLI end-to-end with mock workflow
- Test Streamlit interface with mock workflow
- Example: User input → formatted output display

#### 3. Mock-Based Tests

Use mocks to isolate components from external dependencies:

**LLM Mocking:**
```python
def test_planner_agent_with_mock_llm():
    mock_llm = Mock()
    mock_llm.invoke.return_value = {
        "destination": "Paris",
        "duration_days": 5,
        "budget": 3000.0
    }
    
    state = {"user_request": "I want to visit Paris"}
    result = planner_agent(state, llm=mock_llm)
    
    assert result["destination"] == "Paris"
    assert result["duration_days"] == 5
```

**Workflow Mocking:**
```python
def test_cli_interface_with_mock_workflow():
    mock_workflow = Mock()
    mock_workflow.invoke.return_value = {
        "destination": "Paris",
        "total_cost": 2500.0,
        # ... complete state
    }
    
    output = cli_main(workflow=mock_workflow, input="Paris trip")
    assert "Paris" in output
    assert "$2,500" in output
```

#### 4. Error Scenario Tests

Test error handling paths:

- Missing API key → Configuration error
- LLM API failure → Retry then error message
- Invalid user input → Validation error
- Agent execution failure → Error captured in state

#### 5. Manual Testing Checklist

- [ ] CLI interface accepts input and displays output
- [ ] Web interface loads and processes requests
- [ ] Progress indicators update correctly
- [ ] Download button works in web interface
- [ ] Error messages display clearly
- [ ] Different travel requests produce varied outputs

### Test Organization

```
tests/
├── unit/
│   ├── test_planner_agent.py
│   ├── test_research_agent.py
│   ├── test_itinerary_builder.py
│   ├── test_budget_estimator.py
│   ├── test_configuration.py
│   └── test_formatters.py
├── integration/
│   ├── test_workflow.py
│   ├── test_llm_integration.py
│   ├── test_cli_interface.py
│   └── test_web_interface.py
└── fixtures/
    ├── mock_llm_responses.py
    └── sample_states.py
```

### Testing Tools

- **pytest**: Test framework
- **pytest-mock**: Mocking support
- **unittest.mock**: Python standard mocking
- **responses**: HTTP request mocking (for API tests)
- **streamlit.testing**: Streamlit app testing utilities

## Implementation Notes

### Project Structure

```
multi-agent-travel-planner/
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── planner.py
│   │   ├── research.py
│   │   ├── itinerary_builder.py
│   │   └── budget_estimator.py
│   ├── workflow.py
│   ├── state.py
│   ├── llm_integration.py
│   ├── configuration.py
│   ├── formatters.py
│   ├── cli.py
│   └── web.py
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── requirements.txt
├── README.md
└── pyproject.toml
```

### Dependencies

```
langgraph>=0.0.20
langchain>=0.1.0
langchain-groq>=0.0.1
streamlit>=1.28.0
python-dotenv>=1.0.0
```

### Development Workflow

1. Set up environment with `.env` file containing GROQ_API_KEY
2. Install dependencies: `pip install -r requirements.txt`
3. Run CLI: `python -m src.cli "I want to visit Tokyo for a week"`
4. Run web: `streamlit run src/web.py`
5. Run tests: `pytest tests/`

### Performance Considerations

- Each agent makes 1 LLM API call
- Total workflow: 4 sequential API calls
- Expected latency: 10-30 seconds depending on API response times
- No caching implemented in initial version (future enhancement)

### Future Enhancements

- Response caching to reduce API calls
- Parallel research for multiple destinations
- User feedback loop for itinerary refinement
- Integration with real-time pricing APIs
- Multi-language support
- Export to calendar formats (iCal, Google Calendar)
