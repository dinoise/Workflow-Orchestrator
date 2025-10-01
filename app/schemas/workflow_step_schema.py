from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from models import WorkflowSteps

class WorkflowStepSchema(SQLAlchemyAutoSchema):

    class Meta:
        model = WorkflowSteps
        load_instance = True
        include_fk = True
