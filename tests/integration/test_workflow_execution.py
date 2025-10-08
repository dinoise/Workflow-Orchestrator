"""
Integration Tests for Workflow Execution

Tests end-to-end workflow execution with multiple components.
"""
import pytest
from unittest.mock import Mock
from app.workflows.executor import WorkflowExecutor
from app.workflows.step_executor import StepExecutor
from app.workflows.context import ExecutionContext


@pytest.mark.integration
class TestWorkflowExecutionIntegration:
    """Integration tests for complete workflow execution."""

    def test_full_workflow_execution_success(self, mocker):
        """Test complete workflow execution with all components."""
        # Mock WorkflowService
        mock_service = Mock()
        mock_service.get_workflow_step_by_id.return_value = {
            'id': 1,
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }

        # Mock requests for HTTP action
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'result': 'success'}
        mock_response.raise_for_status = Mock()
        mocker.patch('requests.post', return_value=mock_response)

        # Create execution context
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=3,
            input_data={'user_id': '123'}
        )

        # Create workflow executor (real dependencies, not mocked)
        executor = WorkflowExecutor(service=mock_service)

        # Execute workflow
        steps_order = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]

        executor.execute(context, steps_order)

        # Verify workflow completed successfully
        assert context.completed_steps == 3
        assert context.failed_steps == 0
        assert context.progress_percentage == 100.0

        # Verify all database updates were called
        assert mock_service.update_step_execution.call_count == 6  # 3 running + 3 success
        assert mock_service.update_workflow_execution.call_count == 4  # 3 progress + 1 final

    def test_workflow_stops_on_step_failure(self, mocker):
        """Test that workflow stops when a step fails."""
        # Mock WorkflowService
        mock_service = Mock()
        mock_service.get_workflow_step_by_id.return_value = {
            'id': 1,
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }

        # Mock requests to fail on second call
        import requests
        mock_post = mocker.patch('requests.post')
        mock_response_success = Mock()
        mock_response_success.status_code = 200
        mock_response_success.json.return_value = {'result': 'success'}
        mock_response_success.raise_for_status = Mock()

        mock_post.side_effect = [
            mock_response_success,  # First step succeeds
            requests.exceptions.HTTPError("500 Server Error")  # Second step fails
        ]

        # Create execution context
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=3,
            input_data={'user_id': '123'}
        )

        # Create workflow executor
        executor = WorkflowExecutor(service=mock_service)

        # Execute workflow
        steps_order = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]

        executor.execute(context, steps_order)

        # Verify workflow stopped after failure
        assert context.completed_steps == 1
        assert context.failed_steps == 1
        assert round(context.progress_percentage, 2) == 33.33  # 1 of 3 completed

        # Verify remaining steps were cancelled
        mock_service.cancel_remaining_steps.assert_called_once()

    def test_workflow_with_progress_tracking(self, mocker):
        """Test that workflow tracks progress correctly."""
        # Mock WorkflowService
        mock_service = Mock()
        mock_service.get_workflow_step_by_id.return_value = {
            'id': 1,
            'n8n_workflow_url': 'http://n8n.com/webhook/test',
            'timeout': 30
        }

        # Mock requests
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'result': 'success'}
        mock_response.raise_for_status = Mock()
        mocker.patch('requests.post', return_value=mock_response)

        # Create execution context
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=4,
            input_data={'user_id': '123'}
        )

        # Create workflow executor
        executor = WorkflowExecutor(service=mock_service)

        # Track progress updates
        progress_updates = []

        def capture_progress(*args, **kwargs):
            if 'progress_percentage' in kwargs:
                progress_updates.append(kwargs['progress_percentage'])

        mock_service.update_workflow_execution.side_effect = capture_progress

        # Execute workflow
        steps_order = [
            {'step_id': i, 'step_order': i} for i in range(1, 5)
        ]

        executor.execute(context, steps_order)

        # Verify progress was tracked correctly
        # The final update might happen twice (once at 100% completion, once at finalization)
        # so we check that it contains the expected progression
        assert 25.0 in progress_updates
        assert 50.0 in progress_updates
        assert 75.0 in progress_updates
        assert 100.0 in progress_updates
        # Verify they appear in order (excluding duplicates)
        unique_progress = []
        for p in progress_updates:
            if not unique_progress or p != unique_progress[-1]:
                unique_progress.append(p)
        assert unique_progress == [25.0, 50.0, 75.0, 100.0]
