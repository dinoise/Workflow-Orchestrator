from marshmallow import Schema, fields

class StepExecutionLogCreateSchema(Schema):
    id = fields.Integer()
    step_execution_id = fields.Integer()
    log_level = fields.String()
    log_message = fields.String()
    created_at = fields.DateTime()
