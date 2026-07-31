from extensions import db
from sqlalchemy import Index, Text, Enum, ForeignKey
from datetime import datetime
from utils.utils import CDMX_TZ

class StepExecutions(db.Model):
    """Model for the table step_executions"""
    __tablename__: str = 'step_executions'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, nullable=False)
    execution_id = db.Column(db.BigInteger, ForeignKey('workflow_executions.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    step_id = db.Column(db.Integer, ForeignKey('workflow_steps.id', ondelete='RESTRICT', onupdate='CASCADE'), nullable=False)
    step_order = db.Column(db.SmallInteger, nullable=False)
    execution_status = db.Column(
        Enum('pending', 'queued', 'running', 'success', 'failed', 'skipped', 'timeout', 'cancelled', name='step_execution_status_enum'),
        default='pending'
    )
    started_at = db.Column(db.TIMESTAMP, nullable=True)
    completed_at = db.Column(db.TIMESTAMP, nullable=True)
    execution_time_ms = db.Column(db.Integer, nullable=True, comment='Tiempo de ejecución en ms')
    retry_count = db.Column(db.SmallInteger, default=0)
    error_code = db.Column(db.String(50), nullable=True)
    error_message = db.Column(Text)
    error_stack_trace = db.Column(Text, comment='Stack trace para debugging')
    input_data = db.Column(db.JSON, comment='Datos de entrada del paso')
    output_data = db.Column(db.JSON, comment='Datos de salida del paso')
    n8n_execution_url = db.Column(db.String(100), nullable=True, comment='URL de ejecución en n8n')
    performance_metrics = db.Column(db.JSON, comment='Métricas de rendimiento adicionales')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(CDMX_TZ), nullable=False)
    updated_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(CDMX_TZ), onupdate=lambda: datetime.now(CDMX_TZ), nullable=False)

    __table_args__ = (
        # Índices críticos para rendimiento
        Index('idx_execution_order', 'execution_id', 'step_order'),
        Index('idx_execution_status', 'execution_id', 'execution_status'),
        Index('idx_step_status_date', 'step_id', 'execution_status', 'started_at'),
        Index('idx_status_created', 'execution_status', 'created_at'),
        Index('idx_error_code', 'error_code', 'created_at'),
        Index('idx_n8n_execution', 'n8n_execution_url'),
        Index('idx_execution_time', 'execution_time_ms'),
        Index('idx_performance', 'step_id', 'execution_status', 'execution_time_ms', 'retry_count'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Detalle de ejecución de cada paso'}
    )
