"""
Unit tests for the web module.

Tests the Streamlit web interface functionality including input handling,
workflow execution, progress display, error handling, and output formatting.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.web import web_main
from src.configuration import ConfigurationError


class TestWebMain:
    """Test suite for web_main function."""
    
    @patch('src.web.st')
    def test_page_configuration(self, mock_st):
        """Test that page is configured with correct title and icon."""
        # Arrange
        mock_st.button.return_value = False
        mock_st.text_area.return_value = ""
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        
        # Act
        web_main()
        
        # Assert
        mock_st.set_page_config.assert_called_once_with(
            page_title="Multi-Agent Travel Planner",
            page_icon="✈️",
            layout="wide"
        )
        mock_st.title.assert_called_once_with("✈️ Multi-Agent Travel Planner")
    
    @patch('src.web.st')
    def test_input_text_area_created(self, mock_st):
        """Test that text area for user request is created."""
        # Arrange
        mock_st.button.return_value = False
        mock_st.text_area.return_value = ""
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        
        # Act
        web_main()
        
        # Assert
        mock_st.text_area.assert_called_once()
        call_args = mock_st.text_area.call_args
        assert call_args[0][0] == "Your Travel Request"
        assert call_args[1]['height'] == 100
    
    @patch('src.web.st')
    def test_submit_button_created(self, mock_st):
        """Test that submit button is created."""
        # Arrange
        mock_st.button.return_value = False
        mock_st.text_area.return_value = ""
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        
        # Act
        web_main()
        
        # Assert
        mock_st.button.assert_called_once_with("Plan My Trip", type="primary")
    
    @patch('src.web.st')
    @patch('src.web.load_configuration')
    def test_configuration_error_displayed(self, mock_load_config, mock_st):
        """Test that configuration errors are displayed using st.error()."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = "I want to visit Paris"
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        mock_load_config.side_effect = ConfigurationError("GROQ_API_KEY not set")
        
        # Act
        web_main()
        
        # Assert
        mock_st.error.assert_called_once()
        error_message = mock_st.error.call_args[0][0]
        assert "Configuration Error" in error_message
        assert "GROQ_API_KEY not set" in error_message
    
    @patch('src.web.st')
    @patch('src.web.load_configuration')
    @patch('src.web.create_workflow')
    @patch('src.web.format_travel_plan_web')
    def test_workflow_execution_with_progress(
        self, mock_format, mock_create_workflow, mock_load_config, mock_st
    ):
        """Test that workflow executes with progress bar and status updates."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = "I want to visit Tokyo for a week"
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        mock_load_config.return_value = {"groq_api_key": "test_key"}
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {
            "destination": "Tokyo",
            "duration_days": 7,
            "total_cost": 2500.0
        }
        mock_create_workflow.return_value = mock_workflow
        mock_format.return_value = "# Travel Plan"
        
        # Mock progress bar and status
        mock_progress_bar = Mock()
        mock_status = Mock()
        mock_st.progress.return_value = mock_progress_bar
        mock_st.empty.return_value = mock_status
        mock_spinner = MagicMock()
        mock_st.spinner.return_value.__enter__ = Mock(return_value=mock_spinner)
        mock_st.spinner.return_value.__exit__ = Mock(return_value=False)
        
        # Act
        web_main()
        
        # Assert - workflow was invoked
        mock_workflow.invoke.assert_called_once()
        
        # Assert - progress bar was updated
        assert mock_progress_bar.progress.call_count >= 4
        progress_calls = [call[0][0] for call in mock_progress_bar.progress.call_args_list]
        assert 25 in progress_calls
        assert 50 in progress_calls
        assert 75 in progress_calls
        assert 100 in progress_calls
        
        # Assert - status updates were shown
        assert mock_status.text.call_count >= 4
    
    @patch('src.web.st')
    @patch('src.web.load_configuration')
    @patch('src.web.create_workflow')
    def test_error_in_workflow_displayed(
        self, mock_create_workflow, mock_load_config, mock_st
    ):
        """Test that workflow errors are displayed using st.error()."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = "I want to visit Mars"
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        mock_load_config.return_value = {"groq_api_key": "test_key"}
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {
            "error": "Invalid destination",
            "error_agent": "Planner"
        }
        mock_create_workflow.return_value = mock_workflow
        
        # Mock spinner context
        mock_spinner = MagicMock()
        mock_st.spinner.return_value.__enter__ = Mock(return_value=mock_spinner)
        mock_st.spinner.return_value.__exit__ = Mock(return_value=False)
        mock_st.progress.return_value = Mock()
        mock_st.empty.return_value = Mock()
        
        # Act
        web_main()
        
        # Assert
        mock_st.error.assert_called_once()
        error_message = mock_st.error.call_args[0][0]
        assert "Error in Planner" in error_message
        assert "Invalid destination" in error_message
    
    @patch('src.web.st')
    @patch('src.web.load_configuration')
    @patch('src.web.create_workflow')
    @patch('src.web.format_travel_plan_web')
    def test_successful_plan_display_and_download(
        self, mock_format, mock_create_workflow, mock_load_config, mock_st
    ):
        """Test that successful travel plan is displayed and download button is created."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = "I want to visit London for 5 days"
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        mock_load_config.return_value = {"groq_api_key": "test_key"}
        
        final_state = {
            "destination": "London",
            "duration_days": 5,
            "total_cost": 2000.0,
            "itinerary": []
        }
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = final_state
        mock_create_workflow.return_value = mock_workflow
        
        formatted_plan = "# London Travel Plan\n\n## Itinerary\n..."
        mock_format.return_value = formatted_plan
        
        # Mock spinner context
        mock_spinner = MagicMock()
        mock_st.spinner.return_value.__enter__ = Mock(return_value=mock_spinner)
        mock_st.spinner.return_value.__exit__ = Mock(return_value=False)
        mock_st.progress.return_value = Mock()
        mock_st.empty.return_value = Mock()
        
        # Act
        web_main()
        
        # Assert - format function was called
        mock_format.assert_called_once_with(final_state)
        
        # Assert - markdown was displayed
        mock_st.markdown.assert_called()
        markdown_calls = [call[0][0] for call in mock_st.markdown.call_args_list]
        assert formatted_plan in markdown_calls
        
        # Assert - download button was created
        mock_st.download_button.assert_called_once()
        download_args = mock_st.download_button.call_args[1]
        assert download_args['data'] == formatted_plan
        assert download_args['file_name'] == "travel_plan.md"
        assert download_args['mime'] == "text/markdown"
    
    @patch('src.web.st')
    def test_empty_request_shows_warning(self, mock_st):
        """Test that submitting empty request shows warning."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = ""
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        
        # Act
        web_main()
        
        # Assert
        mock_st.warning.assert_called_once()
        warning_message = mock_st.warning.call_args[0][0]
        assert "enter a travel request" in warning_message.lower()
    
    @patch('src.web.st')
    @patch('src.web.load_configuration')
    @patch('src.web.create_workflow')
    def test_input_disabled_during_processing(
        self, mock_create_workflow, mock_load_config, mock_st
    ):
        """Test that input is disabled during workflow processing."""
        # Arrange
        mock_st.button.return_value = True
        mock_st.text_area.return_value = "I want to visit Rome"
        mock_st.columns.return_value = [MagicMock(), MagicMock()]
        mock_load_config.return_value = {"groq_api_key": "test_key"}
        
        mock_workflow = Mock()
        mock_workflow.invoke.return_value = {"destination": "Rome"}
        mock_create_workflow.return_value = mock_workflow
        
        # Mock spinner context to verify it's used
        mock_spinner = MagicMock()
        mock_st.spinner.return_value.__enter__ = Mock(return_value=mock_spinner)
        mock_st.spinner.return_value.__exit__ = Mock(return_value=False)
        mock_st.progress.return_value = Mock()
        mock_st.empty.return_value = Mock()
        
        # Act
        web_main()
        
        # Assert - spinner was used (which disables input)
        mock_st.spinner.assert_called_once_with("Planning your trip...")
