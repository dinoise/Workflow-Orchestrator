"""
Workflow Executor

Main orchestrator for workflow execution.
"""
from typing import Any

from workflows.context import StepResult
from workflows.context import ExecutionContext
from workflows.step_executor import StepExecutor
from workflows.handlers import ProgressHandler, WorkflowErrorHandler
from services import WorkflowServiceV2
from core import get_logger

logger = get_logger(__name__)


class WorkflowExecutor:
    """
    Main orchestrator for workflow execution.

    This class coordinates the execution of all workflow steps,
    managing the overall flow and delegating step execution to StepExecutor.

    Responsibilities:
    - Iterate through workflow steps in order
    - Coordinate step execution via StepExecutor
    - Handle workflow-level errors
    - Finalize workflow execution
    """

    def __init__(
        self,
        service: WorkflowServiceV2 | None = None,
        step_executor: StepExecutor | None = None,
        progress_handler: ProgressHandler | None = None,
        error_handler: WorkflowErrorHandler | None = None
    ):
        """
        Initialize workflow executor.

        Args:
            service: WorkflowService instance
            step_executor: StepExecutor instance for executing individual steps
            progress_handler: Handler for progress tracking
            error_handler: Handler for error management
        """
        # Service should be passed with dependency injection
        if service is None:
            from extensions import db
            service = WorkflowServiceV2(db_session=db.session)
        self.service = service
        self.error_handler = error_handler or WorkflowErrorHandler(self.service)
        self.progress_handler = progress_handler or ProgressHandler(self.service)
        self.step_executor = step_executor or StepExecutor(
            service=self.service,
            progress_handler=self.progress_handler,
            error_handler=self.error_handler
        )

    def execute(self, context: ExecutionContext, steps_order: list[dict[str, Any]]) -> None:
        """
        Execute the complete workflow.

        Args:
            context: Execution context with workflow state
            steps_order: List of step configurations in execution order

        This method orchestrates the execution of all workflow steps,
        stopping on the first failure unless configured otherwise.
        """
        logger.info(
            f"Starting workflow execution {context.execution_id}",
            extra=context.get_summary()
        )

        try:
            # Execute each step in order
            for step_config in steps_order:
                step_order = step_config['step_order']
                context.current_step_order = step_order

                logger.debug(
                    f"Processing step {step_order} of {context.total_steps}",
                    extra={
                        'execution_id': context.execution_id,
                        'step_order': step_order,
                        'progress': context.progress_percentage
                    }
                )

                # Execute step
                result: StepResult = self.step_executor.execute_step(context, step_config)

                # Check if we should continue
                if not result.should_continue:
                    logger.warning(
                        f"Workflow execution stopped at step {step_order}",
                        extra={
                            'execution_id': context.execution_id,
                            'step_order': step_order,
                            'error_message': result.error_message
                        }
                    )
                    # Error handler already updated workflow status in step_executor
                    return

            # All steps completed successfully
            self._finalize_success(context)

        except Exception as e:
            logger.exception(
                f"Unexpected error in workflow execution",
                extra={'execution_id': context.execution_id}
            )
            self.error_handler.handle_unexpected_error(
                context=context,
                error=e,
                step_order=context.current_step_order
            )

    def _finalize_success(self, context: ExecutionContext) -> None:
        """
        Finalize a successful workflow execution.

        Args:
            context: Current execution context
        """
        logger.info(
            f"Workflow execution {context.execution_id} completed successfully",
            extra=context.get_summary()
        )

        self.progress_handler.finalize_workflow(context)


# Convenience function for backward compatibility
def execute_workflow_sync(
    workflow_id: int,
    execution_id: int,
    total_steps: int,
    steps_order: list[dict[str, Any]],
    input_data: dict[str, Any]
) -> None:
    """
    Execute a workflow synchronously (for use in background threads).

    This function provides a simple interface for the existing threading-based
    execution model, while using the new modular architecture internally.

    Args:
        workflow_id: ID of the workflow to execute
        execution_id: ID of this specific execution
        total_steps: Total number of steps in the workflow
        steps_order: List of step configurations in execution order
        input_data: Input data for the workflow

    Example:
        thread = threading.Thread(
            target=execute_workflow_sync,
            args=(workflow_id, execution_id, total_steps, steps_order, data)
        )
        thread.start()
    """
    # Create execution context
    context = ExecutionContext(
        execution_id=execution_id,
        workflow_id=workflow_id,
        total_steps=total_steps,
        input_data=input_data
    )

    # Create executor and run
    executor = WorkflowExecutor()
    executor.execute(context, steps_order)
