# Multi-Agent Travel Planner System

A collaborative AI system that transforms natural language travel requests into comprehensive travel plans using specialized agents orchestrated through LangGraph.

## Quick Start

```bash
# 1. Clone and navigate to the project
git clone <repository-url>
cd multi-agent-travel-planner

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up your API key
cp .env.example .env
# Edit .env and add your Groq API key

# 4. Run the planner
python -m src.cli "I want to visit Paris for 5 days with a budget of $3000"

# Or launch the web interface
streamlit run src/web.py
```

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [Command-Line Interface](#command-line-interface-cli)
  - [Web Interface](#web-interface-streamlit)
- [Example Travel Requests](#example-travel-requests)
- [Environment Variables](#environment-variables)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Natural Language Input**: Describe your trip in plain English
- **Four Specialized Agents**:
  - **Planner Agent**: Extracts travel parameters from your request
  - **Research Agent**: Gathers destination information and travel tips
  - **Itinerary Builder**: Creates detailed day-by-day schedules
  - **Budget Estimator**: Calculates costs and assesses feasibility
- **Dual Interface**: Command-line and web-based (Streamlit) interfaces
- **Powered by Groq**: Uses llama-3.3-70b-versatile for intelligent planning

## Prerequisites

- Python 3.8 or higher
- Groq API key ([Get one here](https://console.groq.com/))
- pip (Python package installer)

## Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd multi-agent-travel-planner
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

The following packages will be installed:
- `langgraph>=0.0.20` - Workflow orchestration
- `langchain>=0.1.0` - LLM framework
- `langchain-groq>=0.0.1` - Groq API integration
- `streamlit>=1.28.0` - Web interface
- `python-dotenv>=1.0.0` - Environment variable management

### Step 4: Configure Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your Groq API key:
```bash
# Required: Your Groq API key
GROQ_API_KEY=your_actual_api_key_here

# Optional: Model configuration (defaults shown)
MODEL_NAME=llama-3.3-70b-versatile
TEMPERATURE=0.7
MAX_TOKENS=2000
```

**Getting a Groq API Key:**
1. Visit [https://console.groq.com/](https://console.groq.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key to your `.env` file

## Usage

### Command-Line Interface (CLI)

The CLI provides a quick way to generate travel plans from your terminal.

#### Direct Request Mode

Provide your travel request as a command-line argument:

```bash
python -m src.cli "I want to visit Paris for 5 days in June with a budget of $3000"
```

#### Interactive Mode

Use interactive mode to enter your request with a prompt:

```bash
python -m src.cli --interactive
```

Or simply run without arguments:

```bash
python -m src.cli
```

#### CLI Output

The CLI displays:
- Progress indicators as each agent executes
- Complete travel plan with sections for:
  - Travel parameters (destination, dates, budget)
  - Destination research (attractions, tips, cultural info)
  - Day-by-day itinerary
  - Budget breakdown and recommendations

#### Example CLI Session

```bash
$ python -m src.cli "I want to visit Tokyo for a week with my family, budget around $5000"

🔄 Planning your trip...

✓ Extracting travel parameters...
✓ Researching destination...
✓ Building itinerary...
✓ Estimating budget...

============================================================
TRAVEL PLAN
============================================================

[Travel plan details displayed here...]
```

### Web Interface (Streamlit)

The web interface provides a user-friendly GUI with additional features.

#### Starting the Web App

Launch the Streamlit application:

```bash
streamlit run src/web.py
```

The app will open automatically in your default browser at `http://localhost:8501`.

#### Using the Web Interface

1. Enter your travel request in the text area
2. Click "Plan My Trip" button
3. Watch the progress bar as agents work
4. Review your complete travel plan
5. Download the plan as a markdown file using the download button

#### Web Interface Features

- Large text input area for detailed requests
- Real-time progress indicators
- Formatted markdown output with sections
- Download button to save your travel plan
- Error messages displayed inline
- Responsive design for mobile and desktop

## Example Travel Requests

Here are sample requests to help you get started:

### Family Vacation
```
I want to visit Tokyo for a week with my family, budget around $5000. 
We're interested in cultural experiences and kid-friendly activities.
```

### Romantic Getaway
```
Plan a 3-day romantic getaway to Barcelona in September. 
Budget is flexible, looking for nice restaurants and scenic spots.
```

### Adventure Trip
```
I need a 10-day adventure trip to New Zealand, interested in hiking 
and nature. Budget around $4000, prefer outdoor activities.
```

### Business Trip
```
Business trip to London for 4 days in March. Need efficient schedule 
with time for meetings. Budget $2500.
```

### Budget Travel
```
I want to backpack through Thailand for 2 weeks. Very tight budget 
of $1500 total. Looking for authentic local experiences.
```

### Flexible Planning
```
Surprise me with a 5-day trip somewhere warm in December. 
Budget $3000, love beaches and good food.
```

## Project Structure

```
multi-agent-travel-planner/
├── src/
│   ├── agents/          # Agent implementations
│   ├── cli.py           # Command-line interface
│   ├── web.py           # Streamlit web interface
│   ├── workflow.py      # LangGraph orchestration
│   ├── state.py         # Shared state definitions
│   ├── llm_integration.py  # LLM wrapper and utilities
│   ├── configuration.py    # Configuration management
│   └── formatters.py       # Output formatting
├── tests/               # Test suite
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variable template
└── README.md           # This file
```

## Environment Variables

The system uses environment variables for configuration. All variables should be set in your `.env` file.

### Required Variables

#### GROQ_API_KEY
- **Description**: Your Groq API authentication key
- **Required**: Yes
- **Example**: `GROQ_API_KEY=gsk_abc123xyz...`
- **How to get**: Visit [https://console.groq.com/](https://console.groq.com/) and create an API key

### Optional Variables

#### MODEL_NAME
- **Description**: The LLM model to use for agent reasoning
- **Required**: No
- **Default**: `llama-3.3-70b-versatile`
- **Example**: `MODEL_NAME=llama-3.3-70b-versatile`
- **Notes**: Must be a valid Groq model identifier

#### TEMPERATURE
- **Description**: Controls randomness in LLM responses (0.0 = deterministic, 1.0 = creative)
- **Required**: No
- **Default**: `0.7`
- **Example**: `TEMPERATURE=0.7`
- **Valid Range**: 0.0 to 1.0

#### MAX_TOKENS
- **Description**: Maximum number of tokens per LLM response
- **Required**: No
- **Default**: `2000`
- **Example**: `MAX_TOKENS=2000`
- **Notes**: Higher values allow longer responses but may increase API costs

### Example .env File

```bash
# Required
GROQ_API_KEY=gsk_your_actual_api_key_here

# Optional (these are the defaults)
MODEL_NAME=llama-3.3-70b-versatile
TEMPERATURE=0.7
MAX_TOKENS=2000
```

## How It Works

The Multi-Agent Travel Planner uses a sequential workflow where four specialized AI agents collaborate to create comprehensive travel plans.

### Workflow Architecture

```
User Request → Planner Agent → Research Agent → Itinerary Builder → Budget Estimator → Travel Plan
```

### Agent Responsibilities

#### 1. Planner Agent
- Extracts structured parameters from natural language
- Identifies: destination, dates, duration, budget, preferences
- Makes reasonable assumptions for missing information
- Documents all assumptions made

**Example Input**: "I want to visit Paris for 5 days in June with a budget of $3000"

**Example Output**:
- Destination: Paris, France
- Duration: 5 days
- Month: June
- Budget: $3000
- Assumptions: Mid-range accommodation, moderate dining

#### 2. Research Agent
- Gathers destination-specific information
- Provides: top attractions, local tips, cultural insights, practical advice
- Uses LLM's knowledge base for comprehensive research
- Adapts to different destination types (cities, nature, beaches, etc.)

**Example Output**:
- Attractions: Eiffel Tower, Louvre Museum, Notre-Dame, etc.
- Tips: Best times to visit, local customs, transportation options
- Cultural Info: French etiquette, language basics
- Practical Advice: Metro system, safety, tipping customs

#### 3. Itinerary Builder Agent
- Creates detailed day-by-day schedules
- Incorporates attractions from research
- Considers user preferences and travel style
- Provides realistic timing with breaks and travel time
- Organizes activities logically (by location, theme, etc.)

**Example Output**:
- Day 1: Arrival, Eiffel Tower, Seine River cruise
- Day 2: Louvre Museum, Tuileries Garden, Latin Quarter
- Day 3: Versailles day trip
- (etc.)

#### 4. Budget Estimator Agent
- Calculates cost estimates by category
- Categories: accommodation, transportation, activities, meals
- Compares total to user budget
- Provides specific recommendations if over budget
- Uses destination-specific pricing knowledge

**Example Output**:
- Accommodation: $600 (5 nights × $120/night)
- Transportation: $800 (flights + metro)
- Activities: $400 (museum tickets, tours)
- Meals: $500 (5 days × $100/day)
- Total: $2,300 (within $3,000 budget ✓)

### State Management

All agents share a common state object (TypedDict) that flows through the workflow:
- Each agent reads information from previous agents
- Each agent adds its own outputs to the state
- The final state contains the complete travel plan
- Errors are captured in the state for graceful handling

### Technology Stack

- **LangGraph**: Workflow orchestration and state management
- **LangChain**: LLM integration framework
- **Groq API**: Fast LLM inference (llama-3.3-70b-versatile)
- **Streamlit**: Web interface framework
- **Python TypedDict**: Type-safe state definitions

## Troubleshooting

### Common Issues and Solutions

#### "GROQ_API_KEY environment variable is not set"

**Problem**: The system cannot find your Groq API key.

**Solutions**:
1. Verify `.env` file exists in the project root directory
2. Check that `.env` contains `GROQ_API_KEY=your_key_here`
3. Ensure there are no spaces around the `=` sign
4. Verify the key is not wrapped in quotes
5. If using an IDE, restart it to reload environment variables
6. Try running from the project root directory

**Example correct format**:
```bash
GROQ_API_KEY=gsk_abc123xyz
```

#### "Unable to connect to Groq API" or Connection Errors

**Problem**: The system cannot reach the Groq API servers.

**Solutions**:
1. Check your internet connection
2. Verify your API key is valid at [https://console.groq.com/](https://console.groq.com/)
3. Check if Groq API is experiencing outages (check their status page)
4. Verify your firewall isn't blocking the connection
5. Try again in a few minutes (temporary network issues)
6. Check if you've exceeded your API rate limits

#### Import Errors or Module Not Found

**Problem**: Python cannot find required packages.

**Solutions**:
1. Ensure you've installed dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Verify you're using the correct Python environment:
   ```bash
   which python  # macOS/Linux
   where python  # Windows
   ```
3. If using a virtual environment, ensure it's activated:
   ```bash
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate     # Windows
   ```
4. Try reinstalling dependencies:
   ```bash
   pip install --upgrade -r requirements.txt
   ```

#### Streamlit Command Not Found

**Problem**: `streamlit` command is not recognized.

**Solutions**:
1. Verify Streamlit is installed:
   ```bash
   pip install streamlit
   ```
2. Check if it's in your PATH:
   ```bash
   python -m streamlit run src/web.py
   ```
3. Ensure you're in the correct virtual environment

#### Web Interface Not Opening in Browser

**Problem**: Streamlit starts but browser doesn't open.

**Solutions**:
1. Manually open the URL shown in terminal (usually `http://localhost:8501`)
2. Check if port 8501 is already in use:
   ```bash
   # Use a different port
   streamlit run src/web.py --server.port 8502
   ```
3. Try a different browser
4. Check firewall settings

#### "Error in [Agent Name] Agent" Messages

**Problem**: An agent encountered an error during execution.

**Solutions**:
1. Check the specific error message for details
2. Verify your API key has sufficient credits/quota
3. Try a simpler travel request to isolate the issue
4. Check if the error is related to LLM response parsing
5. Review the agent's output for clues about what went wrong

#### Slow Response Times

**Problem**: The system takes a long time to generate plans.

**Explanation**: The system makes 4 sequential API calls (one per agent), which typically takes 10-30 seconds.

**Solutions**:
1. This is normal behavior - be patient
2. Check your internet connection speed
3. Verify Groq API status (may be experiencing high load)
4. Consider using a faster model if available

#### Empty or Incomplete Travel Plans

**Problem**: The generated plan is missing information.

**Solutions**:
1. Provide more detailed travel requests
2. Include key information: destination, duration, budget, preferences
3. Check if the LLM response was truncated (increase MAX_TOKENS)
4. Try rephrasing your request
5. Verify the destination is well-known (obscure locations may have limited data)

#### Python Version Issues

**Problem**: Errors related to Python version compatibility.

**Solutions**:
1. Verify you're using Python 3.8 or higher:
   ```bash
   python --version
   ```
2. Upgrade Python if needed
3. Some features may require Python 3.9+ for TypedDict support

### Getting Help

If you continue experiencing issues:

1. Check the error message carefully - it often contains the solution
2. Review the [Groq API documentation](https://console.groq.com/docs)
3. Verify all prerequisites are met
4. Try running the example requests to isolate the issue
5. Check if the issue is reproducible with different inputs

### Debug Mode

To see more detailed error information, you can modify the code to print the full state:

```python
# In cli.py or web.py, after workflow execution:
import json
print(json.dumps(final_state, indent=2))
```

## Development

### Running Tests

The project includes comprehensive unit and integration tests.

#### Run All Tests
```bash
pytest tests/
```

#### Run Specific Test Suites
```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Specific test file
pytest tests/unit/test_planner_agent.py

# Run with verbose output
pytest -v tests/

# Run with coverage report
pytest --cov=src tests/
```

### Project Structure

```
multi-agent-travel-planner/
├── src/                          # Source code
│   ├── __init__.py              # Package initialization
│   ├── __main__.py              # CLI entry point (python -m src)
│   ├── agents/                  # Agent implementations
│   │   ├── __init__.py
│   │   ├── planner.py          # Planner Agent
│   │   ├── research.py         # Research Agent
│   │   ├── itinerary_builder.py # Itinerary Builder Agent
│   │   └── budget_estimator.py  # Budget Estimator Agent
│   ├── cli.py                   # Command-line interface
│   ├── web.py                   # Streamlit web interface
│   ├── workflow.py              # LangGraph orchestration
│   ├── state.py                 # Shared state definitions (TypedDict)
│   ├── llm_integration.py       # LLM wrapper and utilities
│   ├── configuration.py         # Configuration management
│   └── formatters.py            # Output formatting
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── unit/                    # Unit tests (with mocks)
│   │   ├── test_planner_agent.py
│   │   ├── test_research_agent.py
│   │   ├── test_itinerary_builder_agent.py
│   │   ├── test_budget_estimator_agent.py
│   │   ├── test_configuration.py
│   │   ├── test_formatters.py
│   │   ├── test_llm_integration.py
│   │   ├── test_state.py
│   │   ├── test_workflow.py
│   │   ├── test_cli.py
│   │   └── test_web.py
│   └── integration/             # Integration tests (end-to-end)
│       ├── test_cli_workflow_e2e.py
│       ├── test_web_workflow_e2e.py
│       └── test_error_scenarios.py
├── .streamlit/                   # Streamlit configuration
│   └── config.toml
├── .env.example                  # Environment variable template
├── .env                          # Your environment variables (not in git)
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

### Code Architecture

#### Agent Pattern
Each agent follows a consistent pattern:
```python
def agent_name(state: TravelState) -> TravelState:
    """
    Agent description.
    
    Args:
        state: Current travel state with required fields
    
    Returns:
        Updated state with agent's outputs
    """
    # 1. Extract needed information from state
    # 2. Call LLM with structured prompt
    # 3. Parse LLM response
    # 4. Update state with results
    # 5. Return updated state
```

#### Error Handling
All agents are wrapped with error handling:
```python
def safe_agent_execution(agent_func, agent_name):
    def wrapped(state: TravelState) -> TravelState:
        try:
            return agent_func(state)
        except Exception as e:
            state["error"] = str(e)
            state["error_agent"] = agent_name
            return state
    return wrapped
```

### Adding New Features

#### Adding a New Agent
1. Create agent file in `src/agents/`
2. Implement agent function following the pattern
3. Add agent to workflow in `src/workflow.py`
4. Update `TravelState` in `src/state.py` if needed
5. Write unit tests in `tests/unit/`

#### Modifying Output Format
1. Edit `src/formatters.py`
2. Update `format_travel_plan_cli()` for CLI output
3. Update `format_travel_plan_web()` for web output
4. Test both interfaces

#### Adding Configuration Options
1. Add variable to `.env.example`
2. Update `src/configuration.py` to load the variable
3. Document in README Environment Variables section

### Performance Considerations

- **Sequential Execution**: Agents run one after another (not parallel)
- **API Calls**: 4 LLM API calls per request (one per agent)
- **Typical Latency**: 10-30 seconds total
- **No Caching**: Each request is processed fresh (future enhancement)

### Future Enhancement Ideas

- Response caching to reduce API calls and costs
- Parallel research for multiple destination options
- User feedback loop for itinerary refinement
- Integration with real-time pricing APIs (flights, hotels)
- Multi-language support for international users
- Export to calendar formats (iCal, Google Calendar)
- Image generation for destinations
- Weather forecast integration
- Collaborative planning (multiple users)
- Saved plans and user accounts

## Contributing

Contributions are welcome! Here's how you can help:

### Reporting Issues

If you find a bug or have a suggestion:
1. Check if the issue already exists in the issue tracker
2. Create a new issue with:
   - Clear description of the problem or suggestion
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)

### Contributing Code

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Write or update tests as needed
5. Ensure all tests pass (`pytest tests/`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to your branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Code Style

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and single-purpose
- Write tests for new functionality

### Testing Guidelines

- Write unit tests for new agents or utilities
- Add integration tests for workflow changes
- Ensure tests are isolated and use mocks for external dependencies
- Test both success and error cases

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph) for workflow orchestration
- Powered by [Groq](https://groq.com/) for fast LLM inference
- Web interface built with [Streamlit](https://streamlit.io/)

## Support

- Documentation: This README
- Issues: GitHub Issues
- Groq API: [https://console.groq.com/docs](https://console.groq.com/docs)

---

**Happy Travel Planning! ✈️🌍**
