from marshmallow import Schema, fields

class WorkflowExecutionCreateSchema(Schema):
    id = fields.Integer()
    workflow_id = fields.Integer()
    external_reference_id = fields.String()
    execution_status = fields.String()
    progress_percentage = fields.Float()
    total_steps = fields.Integer()
    completed_steps = fields.Integer()
    failed_steps = fields.Integer()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
    started_at = fields.DateTime()
    created_by = fields.String()
    execution_metadata = fields.Dict()
