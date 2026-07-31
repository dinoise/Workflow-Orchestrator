"""
Workflow Step Schemas

Pydantic schemas for WorkflowStep entity (catalog of available workflow steps).

Note: This represents the step catalog, not the workflow-specific step mapping.
For workflow-step mappings (workflow_id, step_order), see WorkflowStepMappings model.
"""
from pydantic import Field, ConfigDict
from typing import Optional
from datetime import datetime

from schemas.base import BaseSchema


class WorkflowStepBase(BaseSchema):
    """Base workflow step schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class WorkflowStepCreate(WorkflowStepBase):
    """Schema for creating a workflow step."""
    n8n_workflow_url: str = Field(..., min_length=1)
    timeout_seconds: int = Field(default=300, ge=1, le=3600)
    max_retry_attempts: int = Field(default=3, ge=0, le=10)


class WorkflowStepUpdate(BaseSchema):
    """Schema for updating a workflow step."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    n8n_workflow_url: Optional[str] = Field(None, min_length=1)
    timeout_seconds: Optional[int] = Field(None, ge=1, le=3600)
    max_retry_attempts: Optional[int] = Field(None, ge=0, le=10)


class WorkflowStepResponse(WorkflowStepBase):
    """
    Schema for workflow step response.

    Maps to WorkflowSteps model fields.

    Note: Field aliases are used for backward compatibility:
    - timeout_seconds -> timeout (in output)
    - max_retry_attempts -> retry_count (in output)
    """
    id: int
    n8n_workflow_url: str
    # Use field alias to map timeout_seconds -> timeout in output
    timeout_seconds: int = Field(..., serialization_alias='timeout')
    # Use field alias to map max_retry_attempts -> retry_count in output (for backward compatibility)
    max_retry_attempts: int = Field(..., serialization_alias='retry_count')
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
