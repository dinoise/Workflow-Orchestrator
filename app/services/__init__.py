"""
Services Module

Modern service layer using Pydantic for validation and dependency injection pattern.
"""
from services.workflow_service_v2 import WorkflowServiceV2

__all__: list[str] = [
    "WorkflowServiceV2"
]
