"""
Step Execution Schemas

Pydantic schemas for StepExecution entity (execution instances of workflow steps).
"""
from pydantic import Field, ConfigDict
from typing import Optional
from datetime import datetime

from schemas.base import BaseSchema


class StepExecutionBase(BaseSchema):
    """Base step execution schema."""
    execution_id: int
    step_id: int
    step_order: int = Field(ge=1)
    execution_status: str = Field(default="pending")


class StepExecutionCreate(StepExecutionBase):
    """Schema for creating a step execution."""
    pass


class StepExecutionUpdate(BaseSchema):
    """Schema for updating a step execution."""
    execution_status: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time_ms: Optional[int] = Field(None, ge=0)
    output_data: Optional[dict] = None
    input_data: Optional[dict] = None
    n8n_execution_url: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class StepExecutionResponse(StepExecutionBase):
    """Schema for step execution response."""
    id: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time_ms: Optional[int] = None
    output_data: Optional[dict] = None
    input_data: Optional[dict] = None
    n8n_execution_url: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
