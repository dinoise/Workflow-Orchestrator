"""
Unit Tests for ExecutionContext and StepResult

Tests the workflow context data structures.
"""
import pytest
from workflows.context import ExecutionContext, StepResult


@pytest.mark.unit
class TestExecutionContext:
    """Tests for ExecutionContext class."""

    def test_context_initialization(self):
        """Test that ExecutionContext initializes with correct defaults."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=2,
            total_steps=5,
            input_data={"key": "value"}
        )

        assert context.execution_id == 1
        assert context.workflow_id == 2
        assert context.total_steps == 5
        assert context.input_data == {"key": "value"}
        assert context.completed_steps == 0
        assert context.failed_steps == 0
        assert context.skipped_steps == 0
        assert context.current_step_order == 0

    def test_progress_percentage_zero_steps(self):
        """Test progress calculation with zero total steps."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=0,
            input_data={}
        )

        assert context.progress_percentage == 0.0

    def test_progress_percentage_calculation(self):
        """Test progress percentage calculation."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=4,
            input_data={}
        )

        # No steps completed
        assert context.progress_percentage == 0.0

        # 1 of 4 steps
        context.increment_completed()
        assert context.progress_percentage == 25.0

        # 2 of 4 steps
        context.increment_completed()
        assert context.progress_percentage == 50.0

        # 3 of 4 steps
        context.increment_completed()
        assert context.progress_percentage == 75.0

        # 4 of 4 steps
        context.increment_completed()
        assert context.progress_percentage == 100.0

    def test_increment_completed(self):
        """Test increment_completed method."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=5,
            input_data={}
        )

        assert context.completed_steps == 0

        context.increment_completed()
        assert context.completed_steps == 1

        context.increment_completed()
        assert context.completed_steps == 2

    def test_increment_failed(self):
        """Test increment_failed method."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=5,
            input_data={}
        )

        assert context.failed_steps == 0

        context.increment_failed()
        assert context.failed_steps == 1

        context.increment_failed()
        assert context.failed_steps == 2

    def test_increment_skipped(self):
        """Test increment_skipped method."""
        context = ExecutionContext(
            execution_id=1,
            workflow_id=1,
            total_steps=5,
            input_data={}
        )

        assert context.skipped_steps == 0

        context.increment_skipped()
        assert context.skipped_steps == 1

        context.increment_skipped()
        assert context.skipped_steps == 2

    def test_get_summary(self):
        """Test get_summary method."""
        context = ExecutionContext(
            execution_id=123,
            workflow_id=456,
            total_steps=10,
            input_data={"test": "data"}
        )

        context.increment_completed()
        context.increment_completed()
        context.increment_failed()

        summary = context.get_summary()

        assert summary['execution_id'] == 123
        assert summary['workflow_id'] == 456
        assert summary['total_steps'] == 10
        assert summary['completed_steps'] == 2
        assert summary['failed_steps'] == 1
        assert summary['skipped_steps'] == 0
        assert summary['progress_percentage'] == 20.0


@pytest.mark.unit
class TestStepResult:
    """Tests for StepResult class."""

    def test_successful_result(self):
        """Test creating a successful StepResult."""
        result = StepResult(
            success=True,
            execution_time_ms=1500,
            output_data={"result": "success"},
            should_continue=True
        )

        assert result.success is True
        assert result.execution_time_ms == 1500
        assert result.output_data == {"result": "success"}
        assert result.error_message is None
        assert result.should_continue is True

    def test_failed_result(self):
        """Test creating a failed StepResult."""
        result = StepResult(
            success=False,
            execution_time_ms=500,
            error_message="Connection timeout",
            should_continue=False
        )

        assert result.success is False
        assert result.execution_time_ms == 500
        assert result.error_message == "Connection timeout"
        assert result.output_data == {}  # Default empty dict
        assert result.should_continue is False

    def test_result_with_defaults(self):
        """Test StepResult with default values."""
        result = StepResult(
            success=True,
            execution_time_ms=1000
        )

        assert result.success is True
        assert result.execution_time_ms == 1000
        assert result.output_data == {}
        assert result.error_message is None
        assert result.should_continue is True
