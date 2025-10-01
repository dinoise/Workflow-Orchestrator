from marshmallow import Schema, fields

class WorkflowExecutionCreateSchema(Schema):
    id = fields.Integer()
    workflow_id = fields.Integer()
    external_reference_id = fields.String()
    execution_status = fields.String()
    total_steps = fields.Integer()
    completed_steps = fields.Integer()
    failed_steps = fields.Integer()
    started_at = fields.DateTime()
    created_by = fields.String()
    execution_metadata = fields.Dict()
