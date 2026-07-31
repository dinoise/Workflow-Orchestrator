"""
HTTP Step Action for Workflow Execution

This module implements HTTP-based workflow steps, primarily for n8n integration.
"""
import time
import requests
from typing import Any

from workflows.actions.base_action import BaseStepAction
from workflows.context import ExecutionContext, StepResult
from core import get_logger

logger = get_logger(__name__)


class HTTPStepAction(BaseStepAction):
    """
    Execute a workflow step by making an HTTP POST request.

    This is the current implementation for n8n workflow integration.
    """

    def __init__(self, step_config: dict[str, Any], workflow_step_data: dict[str, Any]):
        """
        Initialize HTTP action with step configuration.

        Args:
            step_config: Basic step configuration (step_id, step_order)
            workflow_step_data: Full workflow step data including URL
        """
        super().__init__(step_config)
        self.workflow_step_data = workflow_step_data
        self.n8n_workflow_url = workflow_step_data.get('n8n_workflow_url')
        self.timeout = workflow_step_data.get('timeout', 300)  # 5 minutes default

    def validate(self) -> tuple[bool, str | None]:
        """Validate HTTP-specific configuration."""
        is_valid, error = super().validate()
        if not is_valid:
            return is_valid, error

        if not self.n8n_workflow_url:
            return False, "Missing n8n_workflow_url in workflow step data"

        return True, None

    def execute(self, context: ExecutionContext) -> StepResult:
        """
        Execute HTTP POST request to n8n workflow.

        Args:
            context: Current execution context

        Returns:
            StepResult with execution details
        """
        self.log_execution_start()

        start_time = time.time()

        try:
            # Make POST request to n8n workflow
            response = requests.post(
                self.n8n_workflow_url,
                json=context.input_data,
                timeout=self.timeout
            )
            response.raise_for_status()

            execution_time_ms = int((time.time() - start_time) * 1000)

            # Parse response
            try:
                output_data = response.json()
            except ValueError:
                output_data = {'response_text': response.text}

            result = StepResult(
                success=True,
                execution_time_ms=execution_time_ms,
                output_data=output_data,
                should_continue=True
            )

            self.log_execution_end(result)
            return result

        except requests.Timeout:
            execution_time_ms = int((time.time() - start_time) * 1000)
            error_msg = f"Request timeout after {self.timeout}s"

            result = StepResult(
                success=False,
                execution_time_ms=execution_time_ms,
                output_data={'error': error_msg},
                error_message=error_msg,
                should_continue=False  # Timeout stops workflow
            )

            self.log_execution_end(result)
            return result

        except requests.RequestException as e:
            execution_time_ms = int((time.time() - start_time) * 1000)

            # Extract error response if available
            error_response = {}
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_response = e.response.json()
                except ValueError:
                    error_response = {'error_text': e.response.text}
            else:
                error_response = {'error': str(e)}

            result = StepResult(
                success=False,
                execution_time_ms=execution_time_ms,
                output_data=error_response,
                error_message=str(e),
                should_continue=False  # HTTP errors stop workflow
            )

            self.log_execution_end(result)
            return result

        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)

            result = StepResult(
                success=False,
                execution_time_ms=execution_time_ms,
                output_data={'error': str(e)},
                error_message=str(e),
                should_continue=False  # Unexpected errors stop workflow
            )

            logger.exception(
                "Unexpected error executing HTTP step",
                extra={
                    'step_id': self.step_id,
                    'step_order': self.step_order,
                    'url': self.n8n_workflow_url
                }
            )

            self.log_execution_end(result)
            return result
