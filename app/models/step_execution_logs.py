from extensions import db
from sqlalchemy import Index, Text, Enum, ForeignKey
from datetime import datetime

class StepExecutionLogs(db.Model):
    """Model for the table step_execution_logs"""
    __tablename__: str = 'step_execution_logs'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, nullable=False)
    step_execution_id = db.Column(db.BigInteger, ForeignKey('step_executions.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    log_level = db.Column(
        Enum('debug', 'info', 'warning', 'error', 'critical', name='log_level_enum'),
        default='info'
    )
    log_category = db.Column(db.String(50), nullable=True, comment='Categoría del log para filtrado')
    log_message = db.Column(Text, nullable=False)
    log_data = db.Column(db.JSON)
    source_line = db.Column(db.String(255), nullable=True, comment='Archivo y línea de código fuente')
    user_id = db.Column(db.String(100), nullable=True, comment='Usuario que generó el log si aplica')
    ip_address = db.Column(db.String(45), nullable=True, comment='IP del cliente si aplica')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        # Índices para consultas de logs
        Index('idx_step_execution_level', 'step_execution_id', 'log_level'),
        Index('idx_level_created', 'log_level', 'created_at'),
        Index('idx_category_created', 'log_category', 'created_at'),
        Index('idx_created_at', 'created_at'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'COMPRESSED', 'comment': 'Logs detallados de ejecución de pasos'}
    )
