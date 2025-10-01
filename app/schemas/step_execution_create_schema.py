from marshmallow import Schema, fields

class StepExecutionCreateSchema(Schema):
    id = fields.Integer()
    execution_id = fields.Integer()
    step_id = fields.Integer()
    step_order = fields.Integer()
    execution_status = fields.String()
    started_at = fields.DateTime()
    completed_at = fields.DateTime()
    execution_time_ms = fields.Integer()
    input_data = fields.Dict()
    output_data = fields.Dict()
    n8n_execution_url = fields.String()
    error_code = fields.String()
    error_message = fields.String()
