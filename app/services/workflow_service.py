from sqlalchemy.orm.query import Query
from sqlalchemy import func
from models import Workflows, WorkflowStepMappings, WorkflowExecutions, StepExecutions, WorkflowSteps, StepExecutionLogs
from schemas import WorkflowsSchema, WorkflowTotalStepsSchema, WorkflowStepsOrderSchema, WorkflowExecutionCreateSchema, StepExecutionCreateSchema, WorkflowStepSchema, StepExecutionLogCreateSchema
from extensions import db
from typing import Any
from datetime import datetime
from utils.utils import CDMX_TZ

class WorkflowService:

    @staticmethod
    def get_workflow_id() -> dict[str, Any]:
        """Get active workflow ID"""

        query: Query[Any] = (
            Workflows.query
            .with_entities(Workflows.id)
            .filter(Workflows.is_active == 1)
            .limit(1)
        )

        result = query.one()

        return WorkflowsSchema(many=False).dump(result)

    @staticmethod
    def get_workflow_total_steps(workflow_id: int) -> dict[str, Any]:
        """Get total steps count for a workflow"""

        query: Query[Any] = (
            Workflows.query
            .join(WorkflowStepMappings, Workflows.id == WorkflowStepMappings.workflow_id)
            .with_entities(func.count(WorkflowStepMappings.step_id).label('total_steps'))
            .filter(Workflows.id == workflow_id, Workflows.is_active == 1)
        )

        result = query.one()

        return WorkflowTotalStepsSchema(many=False).dump(result)

    @staticmethod
    def get_workflow_steps_order(workflow_id: int) -> list[dict[str, Any]]:
        """Get step IDs and their order for a workflow"""

        query: Query[Any] = (
            Workflows.query
            .join(WorkflowStepMappings, Workflows.id == WorkflowStepMappings.workflow_id)
            .with_entities(WorkflowStepMappings.step_id, WorkflowStepMappings.step_order)
            .filter(Workflows.id == workflow_id, Workflows.is_active == 1)
        )

        results = query.all()

        return WorkflowStepsOrderSchema(many=True).dump(results)

    @staticmethod
    def create_workflow_execution(workflow_id: int, total_steps: int, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new workflow execution"""

        execution = WorkflowExecutions(
            workflow_id=workflow_id,
            external_reference_id=data['id_oferta'],
            execution_status="running",
            total_steps=total_steps,
            completed_steps=0,
            failed_steps=0,
            started_at=datetime.now(CDMX_TZ),
            created_by='system',
            execution_metadata=data
        )

        db.session.add(execution)
        db.session.commit()

        return WorkflowExecutionCreateSchema(many=False).dump(execution)

    @staticmethod
    def create_step_execution(execution_id: int, step_id: int, step_order: int) -> dict[str, Any]:
        """Create a new step execution"""

        step_execution = StepExecutions(
            execution_id=execution_id,
            step_id=step_id,
            step_order=step_order,
            execution_status='pending',
            started_at=datetime.now()
        )

        db.session.add(step_execution)
        db.session.commit()

        return StepExecutionCreateSchema(many=False).dump(step_execution)

    @staticmethod
    def get_workflow_step_by_id(step_id: int) -> dict[str, Any]:
        """Get workflow step by ID"""

        result = WorkflowSteps.query.filter(WorkflowSteps.id == step_id).one()

        return WorkflowStepSchema(many=False).dump(result)

    @staticmethod
    def update_step_execution(
        execution_id: int,
        step_order: int,
        execution_status: str,
        execution_time_ms: int | None = None,
        n8n_execution_url: str | None = None,
        input_data: dict[str, Any] | None = None,
        output_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Update step execution with flexible parameters"""

        step_execution = StepExecutions.query.filter(
            StepExecutions.execution_id == execution_id,
            StepExecutions.step_order == step_order
        ).one()

        step_execution.execution_status = execution_status

        # Set started_at when status changes to running
        if execution_status == 'running':
            step_execution.started_at = datetime.now(CDMX_TZ)

        # Set completed_at for terminal states
        if execution_status in ['success', 'failed', 'cancelled', 'timeout']:
            step_execution.completed_at = datetime.now(CDMX_TZ)

        # Update optional fields if provided
        if execution_time_ms is not None:
            step_execution.execution_time_ms = execution_time_ms
        if n8n_execution_url is not None:
            step_execution.n8n_execution_url = n8n_execution_url
        if input_data is not None:
            step_execution.input_data = input_data
        if output_data is not None:
            step_execution.output_data = output_data

        db.session.commit()

        return StepExecutionCreateSchema(many=False).dump(step_execution)

    @staticmethod
    def create_step_execution_log(
        execution_id: int,
        step_order: int,
        log_level: str,
        log_message: str
    ) -> dict[str, Any]:
        """Create a log entry for a step execution"""

        # Get step_execution_id
        step_execution = StepExecutions.query.filter(
            StepExecutions.execution_id == execution_id,
            StepExecutions.step_order == step_order
        ).one()

        log = StepExecutionLogs(
            step_execution_id=step_execution.id,
            log_level=log_level,
            log_message=log_message
        )

        db.session.add(log)
        db.session.commit()

        return StepExecutionLogCreateSchema(many=False).dump(log)

    @staticmethod
    def cancel_remaining_steps(execution_id: int, from_step_order: int) -> None:
        """Cancel all pending steps after a failed step"""

        cancelled_steps = StepExecutions.query.filter(
            StepExecutions.execution_id == execution_id,
            StepExecutions.step_order > from_step_order,
            StepExecutions.execution_status == 'pending'
        ).all()

        for step_exec in cancelled_steps:
            step_exec.execution_status = 'cancelled'

            # Create log for cancelled step
            log = StepExecutionLogs(
                step_execution_id=step_exec.id,
                log_level='warning',
                log_message=f'Step cancelled due to failure in step {from_step_order}'
            )
            db.session.add(log)

        db.session.commit()

    @staticmethod
    def update_workflow_execution(
        execution_id: int,
        execution_status: str | None = None,
        completed_steps: int | None = None,
        failed_steps: int | None = None,
        skipped_steps: int | None = None,
        execution_time_ms: int | None = None,
        error_code: str | None = None,
        error_message: str | None = None,
        progress_percentage: float | None = None
    ) -> dict[str, Any]:
        """Update workflow execution with flexible parameters"""

        execution = WorkflowExecutions.query.filter(
            WorkflowExecutions.id == execution_id
        ).one()

        # Update fields if provided
        if execution_status is not None:
            execution.execution_status = execution_status

        if completed_steps is not None:
            execution.completed_steps = completed_steps

        if failed_steps is not None:
            execution.failed_steps = failed_steps

        if skipped_steps is not None:
            execution.skipped_steps = skipped_steps

        if execution_time_ms is not None:
            execution.execution_time_ms = execution_time_ms

        if error_code is not None:
            execution.error_code = error_code

        if error_message is not None:
            execution.error_message = error_message

        if progress_percentage is not None:
            execution.progress_percentage = progress_percentage

        # Set completed_at for terminal states
        if execution_status in ['completed', 'failed', 'cancelled', 'timeout']:
            execution.completed_at = datetime.now(CDMX_TZ)

        db.session.commit()

        return WorkflowExecutionCreateSchema(many=False).dump(execution)

    @staticmethod
    def get_workflow_executions(page: int = 1, per_page: int = 20) -> dict[str, Any]:
        """Get paginated workflow executions"""

        pagination = WorkflowExecutions.query.order_by(
            WorkflowExecutions.id.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)

        items = WorkflowExecutionCreateSchema(many=True).dump(pagination.items)

        return {
            'items': items,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page,
            'per_page': pagination.per_page,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }

    @staticmethod
    def get_execution_detail(execution_id: int) -> dict[str, Any]:
        """Get execution detail with all steps and logs"""

        # Get execution
        execution = WorkflowExecutions.query.filter(
            WorkflowExecutions.id == execution_id
        ).one()

        # Get all step executions with step names ordered by step_order
        step_executions = db.session.query(
            StepExecutions, WorkflowSteps.name
        ).join(
            WorkflowSteps, StepExecutions.step_id == WorkflowSteps.id
        ).filter(
            StepExecutions.execution_id == execution_id
        ).order_by(StepExecutions.step_order.asc()).all()

        # Get logs for each step
        steps_with_logs = []
        for step_exec, step_name in step_executions:
            logs = StepExecutionLogs.query.filter(
                StepExecutionLogs.step_execution_id == step_exec.id
            ).order_by(StepExecutionLogs.created_at.asc()).all()

            step_data = StepExecutionCreateSchema(many=False).dump(step_exec)
            step_data['step_name'] = step_name

            steps_with_logs.append({
                'step_execution': step_data,
                'logs': [{'id': log.id, 'log_level': log.log_level, 'log_message': log.log_message, 'created_at': log.created_at.isoformat()} for log in logs]
            })

        return {
            'execution': WorkflowExecutionCreateSchema(many=False).dump(execution),
            'steps': steps_with_logs
        }

    @staticmethod
    def get_execution_status_updates(execution_id: int) -> dict[str, Any]:
        """Get only changing data for SSE streaming - excludes large static metadata"""

        # CRITICAL: Set isolation level to READ COMMITTED to avoid stale reads
        # This ensures each query sees the latest committed data
        # Reference: https://stackoverflow.com/questions/23797262/sqlalchemy-always-returning-the-same-data
        db.session.connection(execution_options={'isolation_level': 'READ COMMITTED'})

        # Force a fresh query by expiring all cached objects
        # db.session.expire_all()

        # Get execution with only necessary fields
        execution = WorkflowExecutions.query.filter(
            WorkflowExecutions.id == execution_id
        ).one()

        # Serialize execution but exclude large metadata fields
        execution_data = WorkflowExecutionCreateSchema(many=False).dump(execution)

        # Remove large static data that doesn't change during execution
        if 'execution_metadata' in execution_data and execution_data['execution_metadata']:
            metadata = execution_data['execution_metadata']
            # Keep only changing or small metadata
            filtered_metadata = {
                'flow_uuid': metadata.get('flow_uuid'),
                'id_oferta': metadata.get('id_oferta'),
                'selected_plazo': metadata.get('selected_plazo')
            }
            execution_data['execution_metadata'] = filtered_metadata

        # Get all step executions with step names ordered by step_order
        step_executions = db.session.query(
            StepExecutions, WorkflowSteps.name
        ).join(
            WorkflowSteps, StepExecutions.step_id == WorkflowSteps.id
        ).filter(
            StepExecutions.execution_id == execution_id
        ).order_by(StepExecutions.step_order.asc()).all()

        # Get logs for each step
        steps_with_logs = []
        for step_exec, step_name in step_executions:
            logs = StepExecutionLogs.query.filter(
                StepExecutionLogs.step_execution_id == step_exec.id
            ).order_by(StepExecutionLogs.created_at.asc()).all()

            step_data = StepExecutionCreateSchema(many=False).dump(step_exec)
            step_data['step_name'] = step_name

            steps_with_logs.append({
                'step_execution': step_data,
                'logs': [{'id': log.id, 'log_level': log.log_level, 'log_message': log.log_message, 'created_at': log.created_at.isoformat()} for log in logs]
            })

        return {
            'execution': execution_data,
            'steps': steps_with_logs
        }
