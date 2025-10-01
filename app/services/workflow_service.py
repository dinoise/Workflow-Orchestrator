from sqlalchemy.orm.query import Query
from sqlalchemy import func
from models import Workflows, WorkflowStepMappings, WorkflowExecutions, StepExecutions, WorkflowSteps, StepExecutionLogs
from schemas import WorkflowsSchema, WorkflowTotalStepsSchema, WorkflowStepsOrderSchema, WorkflowExecutionCreateSchema, StepExecutionCreateSchema, WorkflowStepSchema, StepExecutionLogCreateSchema
from extensions import db
from typing import Any
from datetime import datetime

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
            started_at=datetime.now(),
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
    def update_step_execution_to_running(execution_id: int, step_order: int) -> dict[str, Any]:
        """Update step execution status to running"""

        step_execution = StepExecutions.query.filter(
            StepExecutions.execution_id == execution_id,
            StepExecutions.step_order == step_order
        ).one()

        step_execution.execution_status = 'running'
        step_execution.started_at = datetime.now()

        db.session.commit()

        return StepExecutionCreateSchema(many=False).dump(step_execution)

    @staticmethod
    def update_step_execution(
        execution_id: int,
        step_order: int,
        execution_time_ms: int,
        n8n_execution_url: str,
        execution_status: str,
        input_data: dict[str, Any],
        output_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Update step execution status to success"""

        step_execution = StepExecutions.query.filter(
            StepExecutions.execution_id == execution_id,
            StepExecutions.step_order == step_order
        ).one()

        step_execution.execution_status = execution_status
        step_execution.completed_at = datetime.now()
        step_execution.execution_time_ms = execution_time_ms
        step_execution.n8n_execution_url = n8n_execution_url
        step_execution.input_data = input_data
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

