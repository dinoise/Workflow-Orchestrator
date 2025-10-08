from services.workflow_service import WorkflowService
from services.workflow_service_v2 import WorkflowServiceV2

__all__: list[str] = [
    "WorkflowService",      # Legacy service with Marshmallow (deprecated)
    "WorkflowServiceV2"     # Modern service with Pydantic (recommended)
]