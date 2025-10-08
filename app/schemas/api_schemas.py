"""
API Request/Response Schemas

Pydantic schemas for API endpoints, requests, and responses.
"""
from pydantic import ConfigDict
from typing import Optional

from schemas.base import BaseSchema
from schemas.workflow_execution_schemas import WorkflowExecutionResponse
from schemas.step_execution_schemas import StepExecutionResponse
from schemas.step_log_schemas import StepExecutionLogResponse


# ==================== Workflow Init ====================

class WorkflowInitRequest(BaseSchema):
    """Schema for workflow initialization request."""
    # Input data is flexible - can contain any keys
    # This is the data that will be passed to n8n workflows
    pass  # Accepts any valid JSON

    model_config = ConfigDict(extra='allow')  # Allow any additional fields


class WorkflowInitResponse(BaseSchema):
    """Schema for workflow initialization response."""
    message: str
    execution_id: int


# ==================== Workflow Execution List/Detail ====================

class WorkflowExecutionListResponse(BaseSchema):
    """
    Schema for paginated workflow executions.

    Matches the pagination format returned by WorkflowServiceV2.get_workflow_executions()
    """
    items: list[WorkflowExecutionResponse]
    total: int
    pages: int
    current_page: int
    per_page: int
    has_next: bool
    has_prev: bool


class StepExecutionWithLogs(BaseSchema):
    """
    Schema for step execution with its logs.

    Used in WorkflowExecutionDetailResponse to represent each step with its logs.
    """
    step_execution: dict  # StepExecutionResponse as dict (includes step_name)
    logs: list[dict]      # List of StepExecutionLogResponse as dicts


class WorkflowExecutionDetailResponse(BaseSchema):
    """
    Schema for detailed workflow execution with steps and logs.

    Matches the structure returned by WorkflowServiceV2.get_execution_detail()
    """
    execution: dict  # WorkflowExecutionResponse as dict
    steps: list[StepExecutionWithLogs]


# ==================== Helper Responses ====================

class ErrorResponse(BaseSchema):
    """Schema for error responses."""
    error: str
    status: Optional[int] = None
    details: Optional[dict] = None


class SuccessResponse(BaseSchema):
    """Schema for generic success responses."""
    message: str
    data: Optional[dict] = None
