"""
Pydantic Schemas for Request/Response Validation

Modern schemas organized by entity for better maintainability.

Usage:
    from schemas import WorkflowExecutionCreate, StepExecutionResponse

    # Validate request data
    data = WorkflowExecutionCreate(**request_json)

    # Convert to dict
    data_dict = data.model_dump()

    # Validate and exclude None values
    data_dict = data.model_dump(exclude_none=True)
"""

# Base
from schemas.base import BaseSchema

# Workflow schemas
from schemas.workflow_schemas import (
    WorkflowBase,
    WorkflowCreate,
    WorkflowResponse,
)

# Workflow Execution schemas
from schemas.workflow_execution_schemas import (
    WorkflowExecutionBase,
    WorkflowExecutionCreate,
    WorkflowExecutionUpdate,
    WorkflowExecutionResponse,
)

# Step Execution schemas
from schemas.step_execution_schemas import (
    StepExecutionBase,
    StepExecutionCreate,
    StepExecutionUpdate,
    StepExecutionResponse,
)

# Step Execution Log schemas
from schemas.step_log_schemas import (
    StepExecutionLogCreate,
    StepExecutionLogResponse,
)

# Workflow Step schemas
from schemas.workflow_step_schemas import (
    WorkflowStepBase,
    WorkflowStepCreate,
    WorkflowStepUpdate,
    WorkflowStepResponse,
)

# API Request/Response schemas
from schemas.api_schemas import (
    WorkflowInitRequest,
    WorkflowInitResponse,
    WorkflowExecutionListResponse,
    StepExecutionWithLogs,
    WorkflowExecutionDetailResponse,
    ErrorResponse,
    SuccessResponse,
)

__all__ = [
    # Base
    "BaseSchema",

    # Workflow schemas
    "WorkflowBase",
    "WorkflowCreate",
    "WorkflowResponse",

    # Workflow Execution schemas
    "WorkflowExecutionBase",
    "WorkflowExecutionCreate",
    "WorkflowExecutionUpdate",
    "WorkflowExecutionResponse",

    # Step Execution schemas
    "StepExecutionBase",
    "StepExecutionCreate",
    "StepExecutionUpdate",
    "StepExecutionResponse",

    # Step Execution Log schemas
    "StepExecutionLogCreate",
    "StepExecutionLogResponse",

    # Workflow Step schemas
    "WorkflowStepBase",
    "WorkflowStepCreate",
    "WorkflowStepUpdate",
    "WorkflowStepResponse",

    # API Request/Response schemas
    "WorkflowInitRequest",
    "WorkflowInitResponse",
    "WorkflowExecutionListResponse",
    "StepExecutionWithLogs",
    "WorkflowExecutionDetailResponse",
    "ErrorResponse",
    "SuccessResponse",
]
