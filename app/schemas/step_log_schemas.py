"""
Step Execution Log Schemas

Pydantic schemas for StepExecutionLog entity (logs for step executions).

Note: Create schema uses execution_id + step_order to find the step_execution_id,
while Response schema shows the actual database fields.
"""
from pydantic import Field, ConfigDict
from typing import Optional
from datetime import datetime

from schemas.base import BaseSchema


class StepExecutionLogCreate(BaseSchema):
    """
    Schema for creating a step execution log.

    These fields are used to identify which step_execution to log to,
    not actual model fields.
    """
    execution_id: int
    step_order: int = Field(ge=1)
    log_level: str = Field(default="info")
    log_message: str = Field(..., min_length=1)


class StepExecutionLogResponse(BaseSchema):
    """
    Schema for step execution log response.

    These are the actual fields from the StepExecutionLogs model.
    """
    id: int
    step_execution_id: int
    log_level: str
    log_message: str
    log_category: Optional[str] = None
    log_data: Optional[dict] = None
    source_line: Optional[str] = None
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
