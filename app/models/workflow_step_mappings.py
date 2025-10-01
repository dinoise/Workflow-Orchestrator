from extensions import db
from sqlalchemy import Index, Text, Enum, ForeignKey
from datetime import datetime

class WorkflowStepMappings(db.Model):
    """Model for the table workflow_step_mappings"""
    __tablename__: str = 'workflow_step_mappings'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    workflow_id = db.Column(db.Integer, ForeignKey('workflows.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    step_id = db.Column(db.Integer, ForeignKey('workflow_steps.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    step_order = db.Column(db.SmallInteger, nullable=False, comment='Orden de ejecución (1, 2, 3...)')
    step_group = db.Column(db.String(50), nullable=True, comment='Grupo para ejecución paralela')
    is_mandatory = db.Column(db.Boolean, default=True, comment='Si el paso es obligatorio')
    on_failure_action = db.Column(
        Enum('stop', 'continue', 'skip_to_next', 'retry_later', 'mark_review', name='on_failure_action_enum'),
        default='stop'
    )
    condition_expression = db.Column(Text, comment='Condición para ejecutar este paso (expresión evaluable)')
    pre_execution_script = db.Column(Text, comment='Script a ejecutar antes del paso')
    post_execution_script = db.Column(Text, comment='Script a ejecutar después del paso')
    weight = db.Column(db.SmallInteger, default=1, comment='Peso del paso para cálculo de progreso')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    created_by = db.Column(db.String(100))

    __table_args__ = (
        # Índice único para evitar duplicados de orden en el mismo flujo
        db.UniqueConstraint('workflow_id', 'step_order', name='unq_workflow_order'),

        # Índices para consultas frecuentes
        Index('idx_workflow_order', 'workflow_id', 'step_order'),
        Index('idx_step_id', 'step_id'),
        Index('idx_workflow_group', 'workflow_id', 'step_group'),
        Index('idx_mandatory', 'workflow_id', 'is_mandatory'),
        Index('idx_created_at', 'created_at'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Mapeo de pasos a flujos con orden de ejecución'}
    )
