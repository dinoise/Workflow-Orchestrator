"""
Workflow Error Handler

Centralizes all error handling logic for workflow execution.
"""
from typing import Any

from workflows.context import ExecutionContext, StepResult
from services import WorkflowServiceV2
from core import get_logger

logger = get_logger(__name__)


class WorkflowErrorHandler:
    """
    Handles errors during workflow execution.

    This class centralizes all error handling logic, eliminating
    the duplicated error handling code that existed before.
    """

    def __init__(self, service: WorkflowServiceV2 | None = None):
        """
        Initialize error handler.

        Args:
            service: WorkflowService instance for database operations
        """
        # Service should be passed with dependency injection
        if service is None:
            from extensions import db
            service = WorkflowServiceV2(db_session=db.session)
        self.service = service

    def handle_step_failure(
        self,
        context: ExecutionContext,
        step_order: int,
        step_result: StepResult,
        n8n_url: str | None = None
    ) -> None:
        """
        Handle a failed step execution.

        This method:
        1. Updates step execution status to 'failed'
        2. Creates error log
        3. Increments failure counters
        4. Cancels remaining steps
        5. Updates workflow execution to 'failed' status

        Args:
            context: Current execution context
            step_order: Order of the failed step
            step_result: Result object containing error details
            n8n_url: URL of the n8n workflow (for logging)
        """
        logger.error(
            f"Step {step_order} failed in execution {context.execution_id}",
            extra={
                'execution_id': context.execution_id,
                'step_order': step_order,
                'error_message': step_result.error_message,
                'execution_time_ms': step_result.execution_time_ms
            }
        )

        try:
            # Update step execution status
            self.service.update_step_execution(
                execution_id=context.execution_id,
                step_order=step_order,
                execution_status='failed',
                execution_time_ms=step_result.execution_time_ms,
                n8n_execution_url=n8n_url,
                input_data=context.input_data,
                output_data=step_result.output_data
            )

            # Create error log
            self.service.create_step_execution_log(
                execution_id=context.execution_id,
                step_order=step_order,
                log_level='error',
                log_message=f"Step failed after {step_result.execution_time_ms}ms: {step_result.error_message}"
            )

            # Update context counters
            context.increment_failed()

            # Cancel remaining steps
            self.service.cancel_remaining_steps(context.execution_id, step_order)

            # Calculate skipped steps
            remaining_steps = context.total_steps - context.completed_steps - context.failed_steps
            context.increment_skipped(remaining_steps)

            # Update workflow execution to failed
            self.service.update_workflow_execution(
                execution_id=context.execution_id,
                execution_status='failed',
                completed_steps=context.completed_steps,
                failed_steps=context.failed_steps,
                skipped_steps=context.skipped_steps,
                progress_percentage=context.progress_percentage,
                error_message=f"Workflow stopped at step {step_order}: {step_result.error_message}"
            )

        except Exception as e:
            logger.exception(
                f"Error while handling step failure",
                extra={
                    'execution_id': context.execution_id,
                    'step_order': step_order,
                    'original_error': step_result.error_message
                }
            )
            raise

    def handle_unexpected_error(
        self,
        context: ExecutionContext,
        error: Exception,
        step_order: int | None = None
    ) -> None:
        """
        Handle unexpected errors that occur outside of step execution.

        Args:
            context: Current execution context
            error: The unexpected exception
            step_order: Step order if error occurred during a specific step
        """
        error_message = f"Unexpected error in workflow execution: {str(error)}"

        logger.exception(
            "Unexpected workflow error",
            extra={
                'execution_id': context.execution_id,
                'step_order': step_order,
                'workflow_id': context.workflow_id
            }
        )

        try:
            self.service.update_workflow_execution(
                execution_id=context.execution_id,
                execution_status='failed',
                completed_steps=context.completed_steps,
                failed_steps=context.failed_steps,
                skipped_steps=context.skipped_steps,
                progress_percentage=context.progress_percentage,
                error_message=error_message
            )

            if step_order is not None:
                self.service.create_step_execution_log(
                    execution_id=context.execution_id,
                    step_order=step_order,
                    log_level='critical',
                    log_message=error_message
                )

        except Exception as e:
            logger.critical(
                f"Failed to log unexpected error to database",
                extra={
                    'execution_id': context.execution_id,
                    'original_error': str(error),
                    'logging_error': str(e)
                }
            )
