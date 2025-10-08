"""
Step Executor

Responsible for executing a single workflow step.
"""
from typing import Any

from workflows.context import ExecutionContext, StepResult
from workflows.actions import BaseStepAction, HTTPStepAction
from workflows.handlers import ProgressHandler, WorkflowErrorHandler
from services import WorkflowServiceV2
from core import get_logger

logger = get_logger(__name__)


class StepExecutor:
    """
    Executes a single workflow step.

    This class handles:
    - Fetching step configuration
    - Creating appropriate action instance (HTTPStepAction, etc.)
    - Updating step execution status (running -> success/failed)
    - Delegating success/error handling to handlers
    """

    def __init__(
        self,
        service: WorkflowServiceV2 | None = None,
        progress_handler: ProgressHandler | None = None,
        error_handler: WorkflowErrorHandler | None = None
    ):
        """
        Initialize step executor.

        Args:
            service: WorkflowService instance for database operations
            progress_handler: Handler for progress updates
            error_handler: Handler for error management
        """
        # Service should be passed with dependency injection
        if service is None:
            from extensions import db
            service = WorkflowServiceV2(db_session=db.session)
        self.service = service
        self.progress_handler = progress_handler or ProgressHandler(self.service)
        self.error_handler = error_handler or WorkflowErrorHandler(self.service)

    def execute_step(
        self,
        context: ExecutionContext,
        step_config: dict[str, Any]
    ) -> StepResult:
        """
        Execute a single workflow step.

        Args:
            context: Current execution context
            step_config: Step configuration dict with step_id and step_order

        Returns:
            StepResult: Result of the step execution

        Raises:
            Exception: If step execution fails catastrophically
        """
        step_id = step_config['step_id']
        step_order = step_config['step_order']

        logger.info(
            f"Executing step {step_order}",
            extra={
                'execution_id': context.execution_id,
                'step_id': step_id,
                'step_order': step_order
            }
        )

        try:
            # Update step execution status to 'running'
            self.service.update_step_execution(
                execution_id=context.execution_id,
                step_order=step_order,
                execution_status='running'
            )

            # Fetch full workflow step data (including n8n URL)
            workflow_step: dict[str, Any] = self.service.get_workflow_step_by_id(step_id)

            # Create action instance (currently only HTTP, but extensible)
            action: BaseStepAction = self._create_action(step_config, workflow_step)

            # Validate action configuration
            is_valid, validation_error = action.validate()
            if not is_valid:
                logger.error(f"Step validation failed: {validation_error}")
                return StepResult(
                    success=False,
                    execution_time_ms=0,
                    error_message=validation_error,
                    should_continue=False
                )

            # Execute the action
            result: StepResult = action.execute(context)

            # Handle result based on success/failure
            if result.success:
                self.progress_handler.handle_step_success(
                    context=context,
                    step_order=step_order,
                    step_result=result,
                    n8n_url=workflow_step.get('n8n_workflow_url')
                )
            else:
                self.error_handler.handle_step_failure(
                    context=context,
                    step_order=step_order,
                    step_result=result,
                    n8n_url=workflow_step.get('n8n_workflow_url')
                )

            return result

        except Exception as e:
            logger.exception(
                f"Unexpected error executing step {step_order}",
                extra={
                    'execution_id': context.execution_id,
                    'step_id': step_id,
                    'step_order': step_order
                }
            )

            # Create error result
            result = StepResult(
                success=False,
                execution_time_ms=0,
                error_message=str(e),
                should_continue=False
            )

            # Handle error
            try:
                self.error_handler.handle_step_failure(
                    context=context,
                    step_order=step_order,
                    step_result=result
                )
            except Exception as handler_error:
                logger.critical(
                    f"Error handler itself failed",
                    extra={
                        'execution_id': context.execution_id,
                        'original_error': str(e),
                        'handler_error': str(handler_error)
                    }
                )

            return result

    def _create_action(
        self,
        step_config: dict[str, Any],
        workflow_step: dict[str, Any]
    ) -> BaseStepAction:
        """
        Create appropriate action instance based on step type.

        Currently only HTTP actions are supported, but this method
        allows easy extension for other action types in the future.

        Args:
            step_config: Basic step configuration
            workflow_step: Full workflow step data

        Returns:
            BaseStepAction: Appropriate action instance

        Future extension example:
            step_type = workflow_step.get('step_type', 'http')
            if step_type == 'http':
                return HTTPStepAction(step_config, workflow_step)
            elif step_type == 'conditional':
                return ConditionalStepAction(step_config, workflow_step)
            elif step_type == 'parallel':
                return ParallelStepAction(step_config, workflow_step)
        """
        # For now, always return HTTPStepAction
        # This can be extended to support different action types
        return HTTPStepAction(step_config, workflow_step)
