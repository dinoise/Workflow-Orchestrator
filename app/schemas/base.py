"""
Base Schema

Base Pydantic schema with common configuration for all schemas.
"""
from pydantic import BaseModel, ConfigDict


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
