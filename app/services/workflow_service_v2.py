"""
WorkflowServiceV2 - Modern Service with Dependency Injection and Pydantic

This is a complete rewrite of WorkflowService using:
- Pydantic schemas instead of Marshmallow
- Dependency Injection pattern
- Type safety and modern Python features
- Better error handling and logging

Migration from WorkflowService to WorkflowServiceV2:
    # Old (static methods + Marshmallow)
    result = WorkflowService.get_workflow_id()

    # New (dependency injection + Pydantic)
    from extensions import db
    service = WorkflowServiceV2(db_session=db.session)
    result = service.get_workflow_id()
"""
from sqlalchemy.orm import Session, scoped_session
from sqlalchemy import func
from typing import Any, Optional
from datetime import datetime

from models import (
    Workflows,
    WorkflowStepMappings,
    WorkflowExecutions,
    StepExecutions,
    WorkflowSteps,
    StepExecutionLogs
)
from schemas import (
    # Pydantic schemas
    WorkflowResponse,
    WorkflowExecutionCreate,
    WorkflowExecutionUpdate,
    WorkflowExecutionResponse,
    StepExecutionCreate,
    StepExecutionUpdate,
    StepExecutionResponse,
    WorkflowStepResponse,
    StepExecutionLogCreate,
    StepExecutionLogResponse
)
from services.base_service import BaseService
from utils.utils import CDMX_TZ
from core import get_logger

logger = get_logger(__name__)


class WorkflowServiceV2(BaseService):
    """
    Modern workflow service with Pydantic and dependency injection.

    All methods return Pydantic models or Python dicts compatible with Pydantic.
    Database operations use injected session for better testability.
    """

    def __init__(self, db_session: Optional[scoped_session[Session]] = None):
        """
        Initialize service with database session.

        Args:
            db_session: SQLAlchemy session. If None, uses global db.session
        """
        super().__init__(db_session)

    # ==================== Workflow Queries ====================

    def get_workflow_id(self) -> dict[str, Any]:
        """
        Get active workflow ID.

        Returns:
            Dict with workflow id

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            result = service.get_workflow_id()
            # {'id': 1}
            ```
        """
        try:
            workflow = (
                self.db.query(Workflows.id)
                .filter(Workflows.is_active == 1)
                .limit(1)
                .one()
            )

            return {'id': workflow.id}

        except Exception as e:
            logger.exception(f"Error getting active workflow ID: {e}")
            raise

    def get_workflow_total_steps(self, workflow_id: int) -> dict[str, Any]:
        """
        Get total steps count for a workflow.

        Args:
            workflow_id: ID of the workflow

        Returns:
            Dict with total_steps count

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            result = service.get_workflow_total_steps(1)
            # {'total_steps': 5}
            ```
        """
        try:
            result = (
                self.db.query(func.count(WorkflowStepMappings.step_id).label('total_steps'))
                .join(Workflows, Workflows.id == WorkflowStepMappings.workflow_id)
                .filter(
                    Workflows.id == workflow_id,
                    Workflows.is_active == 1
                )
                .one()
            )

            return {'total_steps': result.total_steps}

        except Exception as e:
            logger.exception(f"Error getting total steps for workflow {workflow_id}: {e}")
            raise

    def get_workflow_steps_order(self, workflow_id: int) -> list[dict[str, Any]]:
        """
        Get step IDs and their order for a workflow.

        Args:
            workflow_id: ID of the workflow

        Returns:
            List of dicts with step_id and step_order

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            steps = service.get_workflow_steps_order(1)
            # [{'step_id': 1, 'step_order': 1}, {'step_id': 2, 'step_order': 2}]
            ```
        """
        try:
            results = (
                self.db.query(
                    WorkflowStepMappings.step_id,
                    WorkflowStepMappings.step_order
                )
                .join(Workflows, Workflows.id == WorkflowStepMappings.workflow_id)
                .filter(
                    Workflows.id == workflow_id,
                    Workflows.is_active == 1
                )
                .all()
            )

            return [
                {'step_id': row.step_id, 'step_order': row.step_order}
                for row in results
            ]

        except Exception as e:
            logger.exception(f"Error getting steps order for workflow {workflow_id}: {e}")
            raise

    def get_workflow_step_by_id(self, step_id: int) -> dict[str, Any]:
        """
        Get workflow step by ID.

        Args:
            step_id: ID of the step

        Returns:
            Dict with step data using Pydantic schema

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            step = service.get_workflow_step_by_id(1)
            ```
        """
        try:
            step = (
                self.db.query(WorkflowSteps)
                .filter(WorkflowSteps.id == step_id)
                .one()
            )

            # Use Pydantic for validation and serialization with mode='json' for datetime serialization
            return WorkflowStepResponse.model_validate(step).model_dump(mode='json')

        except Exception as e:
            logger.exception(f"Error getting workflow step {step_id}: {e}")
            raise

    # ==================== Execution Management ====================

    def create_workflow_execution(
        self,
        workflow_id: int,
        total_steps: int,
        data: dict[str, Any]
    ) -> dict[str, Any]:
        """
        Create a new workflow execution.

        Args:
            workflow_id: ID of the workflow
            total_steps: Total number of steps
            data: Input data including id_oferta and metadata

        Returns:
            Dict with created execution data

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            execution = service.create_workflow_execution(
                workflow_id=1,
                total_steps=5,
                data={'id_oferta': 'ABC123', 'user_id': '456'}
            )
            ```
        """
        try:
            # Validate input using Pydantic schema
            execution_data = WorkflowExecutionCreate(
                workflow_id=workflow_id,
                execution_status="running",
                total_steps=total_steps,
                completed_steps=0,
                failed_steps=0,
                skipped_steps=0,
                progress_percentage=0.0,
                external_reference_id=data.get('id_oferta'),
                execution_metadata=data,
                created_by='system'
            )

            # Create ORM model from validated Pydantic data
            execution = WorkflowExecutions(
                **execution_data.model_dump(exclude_none=True),
                started_at=datetime.now(CDMX_TZ)
            )

            self.db.add(execution)
            self.commit()

            # Use Pydantic for response with mode='json' for datetime serialization
            return WorkflowExecutionResponse.model_validate(execution).model_dump(mode='json')

        except Exception as e:
            self.rollback()
            logger.exception(f"Error creating workflow execution: {e}")
            raise

    def create_step_execution(
        self,
        execution_id: int,
        step_id: int,
        step_order: int
    ) -> dict[str, Any]:
        """
        Create a new step execution.

        Args:
            execution_id: ID of the workflow execution
            step_id: ID of the step
            step_order: Order of the step

        Returns:
            Dict with created step execution data
        """
        try:
            # Validate input using Pydantic schema
            step_data = StepExecutionCreate(
                execution_id=execution_id,
                step_id=step_id,
                step_order=step_order,
                execution_status='pending'
            )

            # Create ORM model from validated Pydantic data
            step_execution = StepExecutions(
                **step_data.model_dump(),
                started_at=datetime.now(CDMX_TZ)
            )

            self.db.add(step_execution)
            self.commit()

            return StepExecutionResponse.model_validate(step_execution).model_dump(mode='json')

        except Exception as e:
            self.rollback()
            logger.exception(f"Error creating step execution: {e}")
            raise

    def create_step_executions_bulk(
        self,
        execution_id: int,
        steps_order: list[dict[str, Any]]
    ) -> None:
        """
        Create multiple step executions in a single transaction for better performance.

        Args:
            execution_id: ID of the workflow execution
            steps_order: List of dicts with step_id and step_order

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            service.create_step_executions_bulk(
                execution_id=1,
                steps_order=[
                    {'step_id': 1, 'step_order': 1},
                    {'step_id': 2, 'step_order': 2}
                ]
            )
            ```
        """
        try:
            now = datetime.now(CDMX_TZ)
            step_executions = []

            for step in steps_order:
                # Validate input using Pydantic schema
                step_data = StepExecutionCreate(
                    execution_id=execution_id,
                    step_id=step['step_id'],
                    step_order=step['step_order'],
                    execution_status='pending'
                )

                # Create ORM model from validated Pydantic data
                step_execution = StepExecutions(
                    **step_data.model_dump(),
                    started_at=now
                )
                step_executions.append(step_execution)

            # Bulk add all step executions
            self.db.add_all(step_executions)
            self.commit()

            logger.info(f"Created {len(step_executions)} step executions for execution {execution_id}")

        except Exception as e:
            self.rollback()
            logger.exception(f"Error creating step executions in bulk: {e}")
            raise

    def update_step_execution(
        self,
        execution_id: int,
        step_order: int,
        execution_status: str,
        execution_time_ms: Optional[int] = None,
        n8n_execution_url: Optional[str] = None,
        input_data: Optional[dict[str, Any]] = None,
        output_data: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """
        Update step execution with flexible parameters.

        Args:
            execution_id: ID of the workflow execution
            step_order: Order of the step
            execution_status: New status (running, success, failed, etc.)
            execution_time_ms: Execution time in milliseconds
            n8n_execution_url: URL to n8n execution
            input_data: Input data for the step
            output_data: Output data from the step

        Returns:
            Dict with updated step execution data
        """
        try:
            # Validate input using Pydantic schema
            update_data = StepExecutionUpdate(
                execution_status=execution_status,
                execution_time_ms=execution_time_ms,
                n8n_execution_url=n8n_execution_url,
                input_data=input_data,
                output_data=output_data
            )

            # Fetch step execution
            step_execution = (
                self.db.query(StepExecutions)
                .filter(
                    StepExecutions.execution_id == execution_id,
                    StepExecutions.step_order == step_order
                )
                .one()
            )

            # Update with validated data
            step_execution.execution_status = update_data.execution_status

            # Set started_at when status changes to running
            if execution_status == 'running':
                step_execution.started_at = datetime.now(CDMX_TZ)

            # Set completed_at for terminal states
            if execution_status in ['success', 'failed', 'cancelled', 'timeout']:
                step_execution.completed_at = datetime.now(CDMX_TZ)

            # Update optional fields if provided (exclude_none to only set provided values)
            for field, value in update_data.model_dump(exclude_none=True, exclude={'execution_status'}).items():
                setattr(step_execution, field, value)

            self.commit()

            return StepExecutionResponse.model_validate(step_execution).model_dump(mode='json')

        except Exception as e:
            self.rollback()
            logger.exception(f"Error updating step execution: {e}")
            raise

    def update_workflow_execution(
        self,
        execution_id: int,
        execution_status: Optional[str] = None,
        completed_steps: Optional[int] = None,
        failed_steps: Optional[int] = None,
        skipped_steps: Optional[int] = None,
        execution_time_ms: Optional[int] = None,
        error_code: Optional[str] = None,
        error_message: Optional[str] = None,
        progress_percentage: Optional[float] = None
    ) -> dict[str, Any]:
        """
        Update workflow execution with flexible parameters.

        Args:
            execution_id: ID of the workflow execution
            execution_status: New status
            completed_steps: Number of completed steps
            failed_steps: Number of failed steps
            skipped_steps: Number of skipped steps
            execution_time_ms: Total execution time
            error_code: Error code if failed
            error_message: Error message if failed
            progress_percentage: Progress percentage (0-100)

        Returns:
            Dict with updated workflow execution data
        """
        try:
            # Validate input using Pydantic schema
            update_data = WorkflowExecutionUpdate(
                execution_status=execution_status,
                completed_steps=completed_steps,
                failed_steps=failed_steps,
                skipped_steps=skipped_steps,
                execution_time_ms=execution_time_ms,
                error_code=error_code,
                error_message=error_message,
                progress_percentage=progress_percentage
            )

            # Fetch execution
            execution = (
                self.db.query(WorkflowExecutions)
                .filter(WorkflowExecutions.id == execution_id)
                .one()
            )

            # Update with validated data (exclude_none to only set provided values)
            for field, value in update_data.model_dump(exclude_none=True).items():
                setattr(execution, field, value)

            # Set completed_at for terminal states
            if execution_status in ['completed', 'failed', 'cancelled', 'timeout']:
                execution.completed_at = datetime.now(CDMX_TZ)

            self.commit()

            return WorkflowExecutionResponse.model_validate(execution).model_dump(mode='json')

        except Exception as e:
            self.rollback()
            logger.exception(f"Error updating workflow execution {execution_id}: {e}")
            raise

    # ==================== Logging ====================

    def create_step_execution_log(
        self,
        execution_id: int,
        step_order: int,
        log_level: str,
        log_message: str
    ) -> dict[str, Any]:
        """
        Create a log entry for a step execution.

        Args:
            execution_id: ID of the workflow execution
            step_order: Order of the step
            log_level: Log level (info, warning, error)
            log_message: Log message

        Returns:
            Dict with created log entry
        """
        try:
            # Validate input using Pydantic schema
            log_data = StepExecutionLogCreate(
                execution_id=execution_id,
                step_order=step_order,
                log_level=log_level,
                log_message=log_message
            )

            # Get step_execution_id from validated data
            step_execution = (
                self.db.query(StepExecutions)
                .filter(
                    StepExecutions.execution_id == log_data.execution_id,
                    StepExecutions.step_order == log_data.step_order
                )
                .one()
            )

            # Create log with validated data
            log = StepExecutionLogs(
                step_execution_id=step_execution.id,
                log_level=log_data.log_level,
                log_message=log_data.log_message
            )

            self.db.add(log)
            self.commit()

            return StepExecutionLogResponse.model_validate(log).model_dump(mode='json')

        except Exception as e:
            self.rollback()
            logger.exception(f"Error creating step execution log: {e}")
            raise

    def cancel_remaining_steps(self, execution_id: int, from_step_order: int) -> None:
        """
        Cancel all pending steps after a failed step.

        Args:
            execution_id: ID of the workflow execution
            from_step_order: Step order where failure occurred
        """
        try:
            cancelled_steps = (
                self.db.query(StepExecutions)
                .filter(
                    StepExecutions.execution_id == execution_id,
                    StepExecutions.step_order > from_step_order,
                    StepExecutions.execution_status == 'pending'
                )
                .all()
            )

            for step_exec in cancelled_steps:
                step_exec.execution_status = 'cancelled'

                # Create log for cancelled step
                log = StepExecutionLogs(
                    step_execution_id=step_exec.id,
                    log_level='warning',
                    log_message=f'Step cancelled due to failure in step {from_step_order}'
                )
                self.db.add(log)

            self.commit()
            logger.info(f"Cancelled {len(cancelled_steps)} remaining steps for execution {execution_id}")

        except Exception as e:
            self.rollback()
            logger.exception(f"Error cancelling remaining steps: {e}")
            raise

    # ==================== Query Operations ====================

    def get_workflow_executions(
        self,
        page: int = 1,
        per_page: int = 20
    ) -> dict[str, Any]:
        """
        Get paginated workflow executions.

        Args:
            page: Page number (1-indexed)
            per_page: Number of items per page

        Returns:
            Dict with paginated results

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            result = service.get_workflow_executions(page=1, per_page=10)
            # {
            #     'items': [...],
            #     'total': 100,
            #     'pages': 10,
            #     'current_page': 1,
            #     'per_page': 10,
            #     'has_next': True,
            #     'has_prev': False
            # }
            ```
        """
        try:
            pagination = (
                self.db.query(WorkflowExecutions)
                .order_by(WorkflowExecutions.id.desc())
                .paginate(page=page, per_page=per_page, error_out=False)
            )

            # Convert to Pydantic models with mode='json' for datetime serialization
            items = [
                WorkflowExecutionResponse.model_validate(item).model_dump(mode='json')
                for item in pagination.items
            ]

            return {
                'items': items,
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': pagination.page,
                'per_page': pagination.per_page,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }

        except Exception as e:
            logger.exception(f"Error getting workflow executions: {e}")
            raise

    def get_execution_detail(self, execution_id: int) -> dict[str, Any]:
        """
        Get execution detail with all steps and logs.

        Args:
            execution_id: ID of the workflow execution

        Returns:
            Dict with execution, steps, and logs

        Example:
            ```
            service = WorkflowServiceV2(db.session)
            detail = service.get_execution_detail(1)
            # {
            #     'execution': {...},
            #     'steps': [
            #         {
            #             'step_execution': {...},
            #             'logs': [...]
            #         }
            #     ]
            # }
            ```
        """
        try:
            # Get execution
            execution = (
                self.db.query(WorkflowExecutions)
                .filter(WorkflowExecutions.id == execution_id)
                .one()
            )

            # Get all step executions with step names ordered by step_order
            step_executions = (
                self.db.query(StepExecutions, WorkflowSteps.name)
                .join(WorkflowSteps, StepExecutions.step_id == WorkflowSteps.id)
                .filter(StepExecutions.execution_id == execution_id)
                .order_by(StepExecutions.step_order.asc())
                .all()
            )

            # Get logs for each step
            steps_with_logs = []
            for step_exec, step_name in step_executions:
                logs = (
                    self.db.query(StepExecutionLogs)
                    .filter(StepExecutionLogs.step_execution_id == step_exec.id)
                    .order_by(StepExecutionLogs.created_at.asc())
                    .all()
                )

                step_data = StepExecutionResponse.model_validate(step_exec).model_dump(mode='json')
                step_data['step_name'] = step_name

                steps_with_logs.append({
                    'step_execution': step_data,
                    'logs': [
                        StepExecutionLogResponse.model_validate(log).model_dump(mode='json')
                        for log in logs
                    ]
                })

            return {
                'execution': WorkflowExecutionResponse.model_validate(execution).model_dump(mode='json'),
                'steps': steps_with_logs
            }

        except Exception as e:
            logger.exception(f"Error getting execution detail for {execution_id}: {e}")
            raise

    def get_execution_status_updates(self, execution_id: int) -> dict[str, Any]:
        """
        Get only changing data for SSE streaming - excludes large static metadata.

        This method is optimized for real-time updates via Server-Sent Events (SSE).
        It uses READ COMMITTED isolation level to avoid stale reads.

        Args:
            execution_id: ID of the workflow execution

        Returns:
            Dict with execution and steps (with filtered metadata)
        """
        try:
            # CRITICAL: Set isolation level to READ COMMITTED to avoid stale reads
            self.db.connection(execution_options={'isolation_level': 'READ COMMITTED'})

            # Get execution
            execution = (
                self.db.query(WorkflowExecutions)
                .filter(WorkflowExecutions.id == execution_id)
                .one()
            )

            # Serialize execution with mode='json' to convert datetime to ISO strings
            execution_data = WorkflowExecutionResponse.model_validate(execution).model_dump(mode='json')

            # Remove large static data that doesn't change during execution
            if execution_data.get('execution_metadata'):
                metadata = execution_data['execution_metadata']
                # Keep only changing or small metadata
                filtered_metadata = {
                    'flow_uuid': metadata.get('flow_uuid'),
                    'id_oferta': metadata.get('id_oferta'),
                    'selected_plazo': metadata.get('selected_plazo')
                }
                execution_data['execution_metadata'] = filtered_metadata

            # Get all step executions with step names
            step_executions = (
                self.db.query(StepExecutions, WorkflowSteps.name)
                .join(WorkflowSteps, StepExecutions.step_id == WorkflowSteps.id)
                .filter(StepExecutions.execution_id == execution_id)
                .order_by(StepExecutions.step_order.asc())
                .all()
            )

            # Get logs for each step
            steps_with_logs = []
            for step_exec, step_name in step_executions:
                logs = (
                    self.db.query(StepExecutionLogs)
                    .filter(StepExecutionLogs.step_execution_id == step_exec.id)
                    .order_by(StepExecutionLogs.created_at.asc())
                    .all()
                )

                step_data = StepExecutionResponse.model_validate(step_exec).model_dump(mode='json')
                step_data['step_name'] = step_name

                steps_with_logs.append({
                    'step_execution': step_data,
                    'logs': [
                        StepExecutionLogResponse.model_validate(log).model_dump(mode='json')
                        for log in logs
                    ]
                })

            return {
                'execution': execution_data,
                'steps': steps_with_logs
            }

        except Exception as e:
            logger.exception(f"Error getting execution status updates for {execution_id}: {e}")
            raise
