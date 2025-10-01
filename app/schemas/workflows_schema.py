from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from models import Workflows

class WorkflowsSchema(SQLAlchemyAutoSchema):

    class Meta:
        model = Workflows
        only = ('id',)