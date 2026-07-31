"""
Base Action Interface for Workflow Steps

This module defines the abstract base class for all workflow step actions,
following the Strategy Pattern for extensibility.
"""
from abc import ABC, abstractmethod
from typing import Any
import logging

from workflows.context import ExecutionContext, StepResult

logger = logging.getLogger(__name__)


class BaseStepAction(ABC):
    """
    Abstract base class for workflow step actions.

    This class defines the interface that all step action types must implement.
    Using the Strategy Pattern allows easy addition of new step types without
    modifying existing code (Open/Closed Principle).

    Example step types:
    - HTTPStepAction: Makes HTTP requests (current n8n integration)
    - ConditionalStepAction: Executes based on conditions
    - ParallelStepAction: Executes multiple sub-steps in parallel
    - RetryStepAction: Wraps another action with retry logic
    """

    def __init__(self, step_config: dict[str, Any]):
        """
        Initialize the action with step configuration.

        Args:
            step_config: Configuration dict containing step details
        """
        self.step_config = step_config
        self.step_id = step_config.get('step_id')
        self.step_order = step_config.get('step_order')
        self.step_name = step_config.get('name', f'Step {self.step_order}')

    @abstractmethod
    def execute(self, context: ExecutionContext) -> StepResult:
        """
        Execute the step action.

        Args:
            context: Current execution context with all state

        Returns:
            StepResult: Result of the execution including success status,
                       execution time, output data, and error information

        Raises:
            Exception: Any exception should be caught by the caller
        """
        pass

    def validate(self) -> tuple[bool, str | None]:
        """
        Validate step configuration before execution.

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.step_id:
            return False, "Missing step_id in configuration"
        if self.step_order is None:
            return False, "Missing step_order in configuration"
        
        # Future implementation: Getting the self.step_config and validate 'requitered fields'

        return True, None

    def log_execution_start(self) -> None:
        """Log the start of step execution."""
        logger.info(
            f"Starting step execution",
            extra={
                'step_id': self.step_id,
                'step_order': self.step_order,
                'step_name': self.step_name,
                'action_type': self.__class__.__name__
            }
        )

    def log_execution_end(self, result: StepResult) -> None:
        """Log the end of step execution."""
        log_level = logging.INFO if result.success else logging.ERROR
        logger.log(
            log_level,
            f"Step execution {'succeeded' if result.success else 'failed'}",
            extra={
                'step_id': self.step_id,
                'step_order': self.step_order,
                'step_name': self.step_name,
                'execution_time_ms': result.execution_time_ms,
                'success': result.success,
                'error_message': result.error_message
            }
        )
