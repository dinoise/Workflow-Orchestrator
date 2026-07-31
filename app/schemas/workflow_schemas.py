"""
Workflow Schemas

Pydantic schemas for Workflow entity (catalog of workflows).
"""
from pydantic import Field
from typing import Optional
from datetime import datetime

from schemas.base import BaseSchema


class WorkflowBase(BaseSchema):
    """Base workflow schema."""
    id: int
    name: Optional[str] = None
    description: Optional[str] = None


class WorkflowCreate(BaseSchema):
    """Schema for creating a workflow."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class WorkflowResponse(WorkflowBase):
    """Schema for workflow response."""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
