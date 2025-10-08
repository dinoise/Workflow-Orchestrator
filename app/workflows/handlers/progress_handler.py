"""
Workflow Progress Handler

Handles progress tracking and updates for workflow execution.
"""
from workflows.context import ExecutionContext, StepResult
from services import WorkflowServiceV2
from core import get_logger

logger = get_logger(__name__)


class ProgressHandler:
    """
    Manages progress tracking for workflow execution.

    This handler centralizes progress calculation and database updates.
    """

    def __init__(self, service: WorkflowServiceV2 | None = None):
        """
        Initialize progress handler.

        Args:
            service: WorkflowService instance for database operations
        """
        # Service should be passed with dependency injection
        if service is None:
            from extensions import db
            service = WorkflowServiceV2(db_session=db.session)
        self.service = service

    def handle_step_success(
        self,
        context: ExecutionContext,
        step_order: int,
        step_result: StepResult,
        n8n_url: str | None = None
    ) -> None:
        """
        Handle a successful step execution.

        This method:
        1. Updates step execution status to 'success'
        2. Creates success log
        3. Increments completed counter
        4. Updates workflow execution progress

        Args:
            context: Current execution context
            step_order: Order of the completed step
            step_result: Result object containing execution details
            n8n_url: URL of the n8n workflow (for logging)
        """
        logger.info(
            f"Step {step_order} completed successfully",
            extra={
                'execution_id': context.execution_id,
                'step_order': step_order,
                'execution_time_ms': step_result.execution_time_ms
            }
        )

        try:
            # Update step execution status
            self.service.update_step_execution(
                execution_id=context.execution_id,
                step_order=step_order,
                execution_status='success',
                execution_time_ms=step_result.execution_time_ms,
                n8n_execution_url=n8n_url,
                input_data=context.input_data,
                output_data=step_result.output_data
            )

            # Create success log
            self.service.create_step_execution_log(
                execution_id=context.execution_id,
                step_order=step_order,
                log_level='info',
                log_message=f"Step completed successfully in {step_result.execution_time_ms}ms"
            )

            # Update context
            context.increment_completed()

            # Update workflow execution progress
            self.service.update_workflow_execution(
                execution_id=context.execution_id,
                completed_steps=context.completed_steps,
                progress_percentage=context.progress_percentage
            )

        except Exception as e:
            logger.exception(
                f"Error while handling step success",
                extra={
                    'execution_id': context.execution_id,
                    'step_order': step_order
                }
            )
            raise

    def finalize_workflow(self, context: ExecutionContext) -> None:
        """
        Finalize workflow execution.

        Updates workflow execution to 'completed' status with final stats.

        Args:
            context: Current execution context
        """
        logger.info(
            f"Finalizing workflow execution {context.execution_id}",
            extra=context.get_summary()
        )

        try:
            self.service.update_workflow_execution(
                execution_id=context.execution_id,
                execution_status='completed',
                completed_steps=context.completed_steps,
                failed_steps=context.failed_steps,
                skipped_steps=context.skipped_steps,
                progress_percentage=100.0
            )

        except Exception as e:
            logger.exception(
                f"Error finalizing workflow",
                extra={'execution_id': context.execution_id}
            )
            raise
