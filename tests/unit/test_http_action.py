"""
Unit Tests for HTTPStepAction

Tests the HTTP action execution logic.
"""
import pytest
from unittest.mock import Mock, MagicMock
from workflows.actions.http_action import HTTPStepAction
from workflows.context import ExecutionContext


@pytest.mark.unit
class TestHTTPStepAction:
    """Tests for HTTPStepAction class."""

    def test_validation_success(self):
        """Test that validation passes with valid configuration."""
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }

        action = HTTPStepAction(step_config, workflow_step)
        is_valid, error = action.validate()

        assert is_valid is True
        assert error is None

    def test_validation_fails_without_url(self):
        """Test that validation fails when n8n_workflow_url is missing."""
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {'timeout': 30}  # Missing URL

        action = HTTPStepAction(step_config, workflow_step)
        is_valid, error = action.validate()

        assert is_valid is False
        assert "n8n_workflow_url" in error

    def test_validation_fails_with_empty_url(self):
        """Test that validation fails when n8n_workflow_url is empty."""
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': '',  # Empty URL
            'timeout': 30
        }

        action = HTTPStepAction(step_config, workflow_step)
        is_valid, error = action.validate()

        assert is_valid is False
        assert "n8n_workflow_url" in error

    def test_execute_successful_request(self, execution_context, mocker):
        """Test successful HTTP request execution."""
        # Mock time.time to simulate execution time
        mock_time = mocker.patch('time.time')
        mock_time.side_effect = [1000.0, 1000.5]  # 500ms execution time

        # Mock requests.post
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'result': 'success'}
        mock_response.raise_for_status = Mock()

        mock_post = mocker.patch('requests.post', return_value=mock_response)

        # Create action
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }
        action = HTTPStepAction(step_config, workflow_step)

        # Execute
        result = action.execute(execution_context)

        # Verify
        assert result.success is True
        assert result.output_data == {'result': 'success'}
        assert result.should_continue is True
        assert result.execution_time_ms == 500  # 500ms as mocked

        # Verify requests.post was called correctly
        mock_post.assert_called_once()
        call_kwargs = mock_post.call_args.kwargs
        assert call_kwargs['json'] == execution_context.input_data
        assert call_kwargs['timeout'] == 30

    def test_execute_http_error(self, execution_context, mocker):
        """Test handling of HTTP error responses."""
        # Mock requests.post to raise HTTPError
        import requests
        mock_post = mocker.patch('requests.post')
        mock_post.side_effect = requests.exceptions.HTTPError("404 Not Found")

        # Create action
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }
        action = HTTPStepAction(step_config, workflow_step)

        # Execute
        result = action.execute(execution_context)

        # Verify
        assert result.success is False
        assert "404 Not Found" in result.error_message
        assert result.should_continue is False

    def test_execute_connection_error(self, execution_context, mocker):
        """Test handling of connection errors."""
        # Mock requests.post to raise ConnectionError
        import requests
        mock_post = mocker.patch('requests.post')
        mock_post.side_effect = requests.exceptions.ConnectionError("Failed to connect")

        # Create action
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }
        action = HTTPStepAction(step_config, workflow_step)

        # Execute
        result = action.execute(execution_context)

        # Verify
        assert result.success is False
        assert "Failed to connect" in result.error_message
        assert result.should_continue is False

    def test_execute_timeout_error(self, execution_context, mocker):
        """Test handling of timeout errors."""
        # Mock requests.post to raise Timeout
        import requests
        mock_post = mocker.patch('requests.post')
        mock_post.side_effect = requests.exceptions.Timeout("Request timed out")

        # Create action
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }
        action = HTTPStepAction(step_config, workflow_step)

        # Execute
        result = action.execute(execution_context)

        # Verify
        assert result.success is False
        # The actual error message format is "request timeout after 30s"
        assert "request timeout after" in result.error_message.lower() or "timed out" in result.error_message.lower()
        assert result.should_continue is False

    def test_default_timeout(self):
        """Test that default timeout is set correctly."""
        step_config = {'step_id': 1, 'step_order': 1}
        workflow_step = {
            'n8n_workflow_url': 'http://n8n.com/webhook/test'
            # No timeout specified
        }

        action = HTTPStepAction(step_config, workflow_step)

        assert action.timeout == 300  # Default timeout is 5 minutes (300 seconds)
