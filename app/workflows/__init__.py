"""
Workflow Execution Package

This package provides a modular, extensible architecture for workflow execution.

Main Components:
- ExecutionContext: Encapsulates workflow execution state
- BaseStepAction: Abstract interface for step actions (Strategy Pattern)
- HTTPStepAction: Concrete implementation for HTTP-based steps
- StepExecutor: Executes individual workflow steps
- WorkflowExecutor: Orchestrates complete workflow execution
- ProgressHandler: Manages progress tracking
- WorkflowErrorHandler: Centralizes error handling

Usage Example:
    from workflows import WorkflowExecutor, ExecutionContext

    context = ExecutionContext(
        execution_id=123,
        workflow_id=1,
        total_steps=5,
        input_data={"user_id": "abc"}
    )

    executor = WorkflowExecutor()
    executor.execute(context, steps_order)
"""
from workflows.context import ExecutionContext, StepResult
from workflows.executor import WorkflowExecutor, execute_workflow_sync
from workflows.step_executor import StepExecutor
from workflows.handlers import ProgressHandler, WorkflowErrorHandler
from workflows.actions import BaseStepAction, HTTPStepAction

__all__ = [
    'ExecutionContext',
    'StepResult',
    'WorkflowExecutor',
    'execute_workflow_sync',
    'StepExecutor',
    'ProgressHandler',
    'WorkflowErrorHandler',
    'BaseStepAction',
    'HTTPStepAction',
]
