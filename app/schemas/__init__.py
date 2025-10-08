"""
Pydantic Schemas for Request/Response Validation

Modern schemas using Pydantic for:
- Automatic validation
- Type safety
- Better integration with core.config
- OpenAPI documentation support
"""
from schemas.pydantic_schemas import (
    # Workflow schemas
    WorkflowBase,
    WorkflowCreate,
    WorkflowResponse,

    # Workflow Execution schemas
    WorkflowExecutionCreate,
    WorkflowExecutionUpdate,
    WorkflowExecutionResponse,

    # Step Execution schemas
    StepExecutionCreate,
    StepExecutionUpdate,
    StepExecutionResponse,

    # Step Execution Log schemas
    StepExecutionLogCreate,
    StepExecutionLogResponse,

    # Workflow Step schemas
    WorkflowStepCreate,
    WorkflowStepUpdate,
    WorkflowStepResponse,

    # API Request/Response schemas
    WorkflowInitRequest,
    WorkflowInitResponse,
    WorkflowExecutionListResponse,
    WorkflowExecutionDetailResponse,

    # Helper schemas
    ErrorResponse,
    SuccessResponse
)

__all__: list[str] = [
    # Workflow schemas
    "WorkflowBase",
    "WorkflowCreate",
    "WorkflowResponse",

    # Workflow Execution schemas
    "WorkflowExecutionCreate",
    "WorkflowExecutionUpdate",
    "WorkflowExecutionResponse",

    # Step Execution schemas
    "StepExecutionCreate",
    "StepExecutionUpdate",
    "StepExecutionResponse",

    # Step Execution Log schemas
    "StepExecutionLogCreate",
    "StepExecutionLogResponse",

    # Workflow Step schemas
    "WorkflowStepCreate",
    "WorkflowStepUpdate",
    "WorkflowStepResponse",

    # API Request/Response schemas
    "WorkflowInitRequest",
    "WorkflowInitResponse",
    "WorkflowExecutionListResponse",
    "WorkflowExecutionDetailResponse",

    # Helper schemas
    "ErrorResponse",
    "SuccessResponse"
]
