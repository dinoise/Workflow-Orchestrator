from marshmallow import Schema, fields

class WorkflowStepsOrderSchema(Schema):
    step_id = fields.Integer()
    step_order = fields.Integer()
