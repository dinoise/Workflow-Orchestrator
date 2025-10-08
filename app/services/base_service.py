"""
Base Service with Dependency Injection

This module provides a base service class that uses dependency injection
for better testability and flexibility.

Benefits of this approach:
1. Easy to test - can inject mock dependencies
2. Clear dependencies - all dependencies are explicit in __init__
3. Flexible - can swap implementations without changing service code
4. Follows SOLID principles - Dependency Inversion Principle

Usage Example:
    # Old way (static methods):
    result = WorkflowService.get_workflow_by_id(1)

    # New way (dependency injection):
    service = WorkflowServiceV2(db_session=db.session)
    result = service.get_workflow_by_id(1)

    # For testing:
    service = WorkflowServiceV2(db_session=mock_session)
    result = service.get_workflow_by_id(1)
"""
from typing import Optional, Any
from sqlalchemy.orm import Session
from core import get_logger

logger = get_logger(__name__)


class BaseService:
    """
    Base service class with dependency injection.

    All services should inherit from this class and receive their
    dependencies through __init__.
    """

    def __init__(self, db_session: Optional[Session] = None):
        """
        Initialize service with dependencies.

        Args:
            db_session: SQLAlchemy session for database operations.
                        If None, will use the global db.session (for backwards compatibility)
        """
        if db_session is None:
            # Fallback to global db for backwards compatibility
            from extensions import db
            self.db = db.session
        else:
            self.db = db_session

        self.logger = logger

    def commit(self) -> None:
        """Commit the current transaction."""
        try:
            self.db.commit()
        except Exception as e:
            self.logger.error(f"Error committing transaction: {e}")
            self.db.rollback()
            raise

    def rollback(self) -> None:
        """Rollback the current transaction."""
        self.db.rollback()

    def flush(self) -> None:
        """Flush pending changes."""
        self.db.flush()


# ==================== Example: Refactored WorkflowService ====================

