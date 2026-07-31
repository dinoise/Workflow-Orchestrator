"""
Workflow Execution Schemas

Pydantic schemas for WorkflowExecution entity (execution instances of workflows).
"""
from pydantic import Field, ConfigDict, field_validator
from typing import Optional, Any
from datetime import datetime

from schemas.base import BaseSchema


class WorkflowExecutionBase(BaseSchema):
    """Base workflow execution schema."""
    workflow_id: int
    execution_status: str = Field(default="pending")
    progress_percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    total_steps: int = Field(ge=0)
    completed_steps: int = Field(default=0, ge=0)
    failed_steps: int = Field(default=0, ge=0)
    skipped_steps: int = Field(default=0, ge=0)


class WorkflowExecutionCreate(WorkflowExecutionBase):
    """Schema for creating a workflow execution."""
    external_reference_id: Optional[str] = None
    execution_metadata: Optional[dict] = Field(default_factory=dict)
    created_by: Optional[str] = None

    @field_validator('external_reference_id', mode='before')
    @classmethod
    def convert_external_reference_to_str(cls, v: Any) -> Optional[str]:
        """Convert external_reference_id to string if it's not None."""
        if v is None:
            return v
        return str(v)


class WorkflowExecutionUpdate(BaseSchema):
    """Schema for updating a workflow execution."""
    execution_status: Optional[str] = None
    progress_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    completed_steps: Optional[int] = Field(None, ge=0)
    failed_steps: Optional[int] = Field(None, ge=0)
    skipped_steps: Optional[int] = Field(None, ge=0)
    execution_metadata: Optional[dict] = None
    execution_time_ms: Optional[int] = Field(None, ge=0)
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class WorkflowExecutionResponse(WorkflowExecutionBase):
    """Schema for workflow execution response."""
    id: int
    external_reference_id: Optional[str] = None
    execution_metadata: Optional[dict] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_by: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    @field_validator('external_reference_id', mode='before')
    @classmethod
    def convert_external_reference_to_str(cls, v: Any) -> Optional[str]:
        """Convert external_reference_id to string if it's not None."""
        if v is None:
            return v
        return str(v)
