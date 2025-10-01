from marshmallow import Schema, fields

class StepExecutionCreateSchema(Schema):
    id = fields.Integer()
    execution_id = fields.Integer()
    step_id = fields.Integer()
    execution_time_ms = fields.Integer()
    started_at = fields.DateTime()
    completed_at = fields.DateTime()
    step_order = fields.Integer()
    execution_status = fields.String()
