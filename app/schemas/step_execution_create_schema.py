from marshmallow import Schema, fields

class StepExecutionCreateSchema(Schema):
    id = fields.Integer()
    execution_id = fields.Integer()
    step_id = fields.Integer()
    step_order = fields.Integer()
    execution_status = fields.String()
