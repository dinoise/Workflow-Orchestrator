"""
Pydantic Schemas for Request/Response Validation

Modern replacement for Marshmallow schemas with:
- Automatic validation
- Type safety
- Better integration with core.config (already uses Pydantic)
- OpenAPI documentation support

Usage:
    from schemas.pydantic_schemas import WorkflowExecutionCreate

    # Validate request data
    data = WorkflowExecutionCreate(**request_json)

    # Convert to dict
    data_dict = data.model_dump()

    # Validate and exclude None values
    data_dict = data.model_dump(exclude_none=True)
"""
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Any
from datetime import datetime


# ==================== Base Schemas ====================

class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        # Allow populating by field name or alias
        populate_by_name=True,
        # Validate on assignment
        validate_assignment=True,
        # Use enum values instead of enum objects
        use_enum_values=True,
        # Allow extra fields (for backwards compatibility)
        extra='ignore'
    )


# ==================== Workflow Schemas ====================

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


# ==================== Workflow Execution Schemas ====================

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


# ==================== Step Execution Schemas ====================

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


# ==================== Step Execution Log Schemas ====================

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

# ==================== Workflow Step Schemas ====================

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
    Note: This is the step catalog, not the step mapping.
    For workflow-specific step info (workflow_id, step_order), use WorkflowStepMappingResponse.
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


# ==================== API Request/Response Schemas ====================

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


class WorkflowExecutionListResponse(BaseSchema):
    """Schema for paginated workflow executions."""
    executions: list[WorkflowExecutionResponse]
    total: int
    page: int
    per_page: int


class WorkflowExecutionDetailResponse(BaseSchema):
    """Schema for detailed workflow execution with steps and logs."""
    execution: WorkflowExecutionResponse
    steps: list[StepExecutionResponse]
    logs: list[StepExecutionLogResponse]


# ==================== Helper Schemas ====================

class ErrorResponse(BaseSchema):
    """Schema for error responses."""
    error: str
    status: Optional[int] = None
    details: Optional[dict] = None


class SuccessResponse(BaseSchema):
    """Schema for generic success responses."""
    message: str
    data: Optional[dict] = None
