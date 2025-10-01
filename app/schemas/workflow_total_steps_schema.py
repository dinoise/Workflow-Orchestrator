from marshmallow import Schema, fields

class WorkflowTotalStepsSchema(Schema):
    total_steps = fields.Integer()
