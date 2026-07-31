from extensions import db
from sqlalchemy import Index, Text, Enum, ForeignKey, DECIMAL
from datetime import datetime
from utils.utils import CDMX_TZ

class WorkflowExecutions(db.Model):
    """Model for the table workflow_executions"""
    __tablename__: str = 'workflow_executions'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, nullable=False)
    workflow_id = db.Column(db.Integer, ForeignKey('workflows.id', ondelete='RESTRICT', onupdate='CASCADE'), nullable=False)
    parent_execution_id = db.Column(db.BigInteger, ForeignKey('workflow_executions.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=True, comment='Para sub-flujos')
    external_reference_id = db.Column(db.String(100), comment='ID del cliente o solicitud')
    execution_status = db.Column(
        Enum('pending', 'queued', 'running', 'completed', 'failed', 'cancelled', 'timeout', 'paused', name='execution_status_enum'),
        default='pending'
    )
    priority = db.Column(db.SmallInteger, default=5, comment='Prioridad de ejecución (1-10)')
    total_steps = db.Column(db.SmallInteger, default=0)
    completed_steps = db.Column(db.SmallInteger, default=0)
    failed_steps = db.Column(db.SmallInteger, default=0)
    skipped_steps = db.Column(db.SmallInteger, default=0)
    progress_percentage = db.Column(DECIMAL(5, 2), default=0.00, comment='Porcentaje de progreso')
    started_at = db.Column(db.TIMESTAMP, nullable=True)
    completed_at = db.Column(db.TIMESTAMP, nullable=True)
    execution_time_ms = db.Column(db.BigInteger, nullable=True, comment='Tiempo total de ejecución en ms')
    error_code = db.Column(db.String(50), nullable=True)
    error_message = db.Column(Text)
    retry_count = db.Column(db.SmallInteger, default=0)
    execution_metadata = db.Column(db.JSON, comment='Datos adicionales de contexto')
    tags = db.Column(db.JSON, comment='Etiquetas para filtrado y búsqueda')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(CDMX_TZ), nullable=False)
    created_by = db.Column(db.String(100))
    updated_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(CDMX_TZ), onupdate=lambda: datetime.now(CDMX_TZ), nullable=False)

    __table_args__ = (
        # Índices para consultas de alto rendimiento
        Index('idx_status_priority', 'execution_status', 'priority', 'created_at'),
        Index('idx_workflow_status_date', 'workflow_id', 'execution_status', 'started_at'),
        Index('idx_external_ref', 'external_reference_id', 'created_at'),
        Index('idx_started_completed', 'started_at', 'completed_at'),
        Index('idx_created_at', 'created_at'),
        Index('idx_parent_execution', 'parent_execution_id'),
        Index('idx_error_code', 'error_code', 'created_at'),
        Index('idx_date_range', 'started_at', 'completed_at', 'execution_status'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Registro de ejecuciones de flujos de trabajo'}
    )
