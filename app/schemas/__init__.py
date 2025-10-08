# ==================== Legacy Marshmallow Schemas ====================
# Keeping for backwards compatibility - will be deprecated
from schemas.workflows_schema import WorkflowsSchema
from schemas.workflow_total_steps_schema import WorkflowTotalStepsSchema
from schemas.workflow_steps_order_schema import WorkflowStepsOrderSchema
from schemas.workflow_execution_create_schema import WorkflowExecutionCreateSchema
from schemas.step_execution_create_schema import StepExecutionCreateSchema
from schemas.workflow_step_schema import WorkflowStepSchema
from schemas.step_execution_log_create_schema import StepExecutionLogCreateSchema

# ==================== Modern Pydantic Schemas ====================
# Use these for new code - better validation and type safety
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
    # Legacy Marshmallow (deprecated)
    "WorkflowsSchema",
    "WorkflowTotalStepsSchema",
    "WorkflowStepsOrderSchema",
    "WorkflowExecutionCreateSchema",
    "StepExecutionCreateSchema",
    "WorkflowStepSchema",
    "StepExecutionLogCreateSchema",

    # Modern Pydantic (recommended)
    "WorkflowBase",
    "WorkflowCreate",
    "WorkflowResponse",
    "WorkflowExecutionCreate",
    "WorkflowExecutionUpdate",
    "WorkflowExecutionResponse",
    "StepExecutionCreate",
    "StepExecutionUpdate",
    "StepExecutionResponse",
    "StepExecutionLogCreate",
    "StepExecutionLogResponse",
    "WorkflowStepCreate",
    "WorkflowStepUpdate",
    "WorkflowStepResponse",
    "WorkflowInitRequest",
    "WorkflowInitResponse",
    "WorkflowExecutionListResponse",
    "WorkflowExecutionDetailResponse",
    "ErrorResponse",
    "SuccessResponse"
]