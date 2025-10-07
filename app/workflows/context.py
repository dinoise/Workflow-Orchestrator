"""
Workflow Execution Context

This module provides the ExecutionContext class that encapsulates all state
and metadata for a workflow execution.
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionContext:
    """
    Encapsulates all state for a workflow execution.

    This class provides a single source of truth for execution state,
    eliminating the need to pass multiple parameters between functions.

    Attributes:
        execution_id: Unique identifier for this execution
        workflow_id: ID of the workflow being executed
        total_steps: Total number of steps in the workflow
        completed_steps: Number of successfully completed steps
        failed_steps: Number of failed steps
        skipped_steps: Number of skipped steps (after a failure)
        input_data: Original input data for the workflow
        current_step_order: Currently executing step order (0-based)
    """
    execution_id: int
    workflow_id: int
    total_steps: int
    input_data: dict[str, Any]

    # Counters
    completed_steps: int = 0
    failed_steps: int = 0
    skipped_steps: int = 0

    # Current state
    current_step_order: int = 0

    # Metadata
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def progress_percentage(self) -> float:
        """Calculate current progress percentage based on completed steps."""
        if self.total_steps == 0:
            return 0.0
        return (self.completed_steps / self.total_steps) * 100.0

    @property
    def is_completed(self) -> bool:
        """Check if all steps have been processed."""
        return (self.completed_steps + self.failed_steps + self.skipped_steps) >= self.total_steps

    @property
    def has_failures(self) -> bool:
        """Check if any steps have failed."""
        return self.failed_steps > 0

    def increment_completed(self) -> None:
        """Increment the completed steps counter."""
        self.completed_steps += 1

    def increment_failed(self) -> None:
        """Increment the failed steps counter."""
        self.failed_steps += 1

    def increment_skipped(self, count: int = 1) -> None:
        """Increment the skipped steps counter."""
        self.skipped_steps += count

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of the execution state."""
        return {
            'execution_id': self.execution_id,
            'workflow_id': self.workflow_id,
            'total_steps': self.total_steps,
            'completed_steps': self.completed_steps,
            'failed_steps': self.failed_steps,
            'skipped_steps': self.skipped_steps,
            'progress_percentage': self.progress_percentage,
            'is_completed': self.is_completed,
            'has_failures': self.has_failures
        }


@dataclass
class StepResult:
    """
    Result of executing a single workflow step.

    Attributes:
        success: Whether the step executed successfully
        execution_time_ms: Time taken to execute the step in milliseconds
        output_data: Data returned from the step execution
        error_message: Error message if the step failed
        should_continue: Whether workflow execution should continue
    """
    success: bool
    execution_time_ms: int
    output_data: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None
    should_continue: bool = True

    @property
    def status(self) -> str:
        """Get the status string for this result."""
        return 'success' if self.success else 'failed'
