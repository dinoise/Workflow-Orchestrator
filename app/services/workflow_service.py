from flask_sqlalchemy.query import Query
from models import Workflows

class WorkflowService:

    @staticmethod
    def get_workflow():
        """Get all active workflow IDs"""

        query: Query = (
            Workflows.query
            .filter(Workflows.is_active == 1)
            .limit(1)
        )

        results = query.one()

        return results

