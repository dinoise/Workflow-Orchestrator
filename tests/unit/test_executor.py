"""
Unit Tests for WorkflowExecutor

Tests the main workflow orchestration logic.
"""
import pytest
from unittest.mock import Mock, MagicMock
from workflows.executor import WorkflowExecutor
from workflows.context import ExecutionContext, StepResult


@pytest.mark.unit
class TestWorkflowExecutor:
    """Tests for WorkflowExecutor class."""

    def test_executor_initialization(self):
        """Test that WorkflowExecutor initializes correctly."""
        executor = WorkflowExecutor()

        assert executor.service is not None
        assert executor.step_executor is not None
        assert executor.progress_handler is not None
        assert executor.error_handler is not None

    def test_execute_successful_workflow(self, execution_context, mocker):
        """Test executing a workflow with all successful steps."""
        # Mock dependencies
        mock_service = Mock()
        mock_step_executor = Mock()
        mock_progress_handler = Mock()

        # Setup mock step executor to return success
        success_result = StepResult(
            success=True,
            execution_time_ms=1000,
            should_continue=True
        )
        mock_step_executor.execute_step.return_value = success_result

        # Create executor with mocked dependencies
        executor = WorkflowExecutor(
            service=mock_service,
            step_executor=mock_step_executor,
            progress_handler=mock_progress_handler
        )

        # Execute workflow with 3 steps
        steps_order = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]

        executor.execute(execution_context, steps_order)

        # Verify step executor was called for each step
        assert mock_step_executor.execute_step.call_count == 3

        # Verify progress handler finalized the workflow
        mock_progress_handler.finalize_workflow.assert_called_once()

    def test_execute_stops_on_failure(self, execution_context, mocker):
        """Test that workflow execution stops when a step fails."""
        # Mock dependencies
        mock_step_executor = Mock()
        mock_progress_handler = Mock()

        # Setup mock step executor to fail on second step
        results = [
            StepResult(success=True, execution_time_ms=1000, should_continue=True),
            StepResult(success=False, execution_time_ms=500, error_message="Failed", should_continue=False)
        ]
        mock_step_executor.execute_step.side_effect = results

        # Create executor with mocked dependencies
        executor = WorkflowExecutor(
            step_executor=mock_step_executor,
            progress_handler=mock_progress_handler
        )

        # Execute workflow with 3 steps
        steps_order = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]

        executor.execute(execution_context, steps_order)

        # Verify execution stopped after 2 steps
        assert mock_step_executor.execute_step.call_count == 2

        # Verify finalize_workflow was NOT called (workflow failed)
        mock_progress_handler.finalize_workflow.assert_not_called()

    def test_execute_handles_unexpected_error(self, execution_context, mocker):
        """Test that executor handles unexpected errors gracefully."""
        # Mock dependencies
        mock_step_executor = Mock()
        mock_error_handler = Mock()

        # Setup mock step executor to raise exception
        mock_step_executor.execute_step.side_effect = Exception("Unexpected error")

        # Create executor with mocked dependencies
        executor = WorkflowExecutor(
            step_executor=mock_step_executor,
            error_handler=mock_error_handler
        )

        # Execute workflow with 1 step
        steps_order = [{'step_id': 1, 'step_order': 1}]

        executor.execute(execution_context, steps_order)

        # Verify error handler was called
        mock_error_handler.handle_unexpected_error.assert_called_once()

    def test_execute_updates_current_step_order(self, execution_context, mocker):
        """Test that executor updates current_step_order during execution."""
        # Mock dependencies
        mock_step_executor = Mock()
        mock_step_executor.execute_step.return_value = StepResult(
            success=True,
            execution_time_ms=1000,
            should_continue=True
        )

        # Create executor
        executor = WorkflowExecutor(step_executor=mock_step_executor)

        # Execute workflow with 3 steps
        steps_order = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]

        executor.execute(execution_context, steps_order)

        # Verify current_step_order was updated to last step
        assert execution_context.current_step_order == 3
