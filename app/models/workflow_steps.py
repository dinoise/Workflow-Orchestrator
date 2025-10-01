from extensions import db
from sqlalchemy import Index, Text, Enum
from datetime import datetime

class WorkflowSteps(db.Model):
    """Model for the table workflow_steps"""
    __tablename__: str = 'workflow_steps'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(Text)
    n8n_workflow_url = db.Column(db.String(100), nullable=False, comment='URL del workflow en n8n para invocación')
    step_type = db.Column(
        Enum('validation', 'process', 'notification', 'decision', 'external_api', 'data_transform', name='step_type_enum'),
        default='validation'
    )
    category = db.Column(db.String(50), nullable=True, comment='Categoría del paso para agrupación')
    max_retry_attempts = db.Column(db.SmallInteger, default=3)
    retry_delay_ms = db.Column(db.Integer, default=5000, comment='Delay entre reintentos en ms')
    timeout_seconds = db.Column(db.Integer, default=300)
    is_active = db.Column(db.Boolean, default=True)
    is_async = db.Column(db.Boolean, default=False, comment='Si el paso se ejecuta de forma asíncrona')
    required_permissions = db.Column(db.JSON, comment='Permisos requeridos para ejecutar este paso')
    config_params = db.Column(db.JSON, comment='Parámetros de configuración adicionales')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = db.Column(db.TIMESTAMP, nullable=True)

    __table_args__ = (
        # Índice único para ID de n8n
        db.UniqueConstraint('n8n_workflow_url', name='unq_n8n_url'),

        # Índices para búsquedas y filtros
        Index('idx_step_type_active', 'step_type', 'is_active'),
        Index('idx_category_active', 'category', 'is_active'),
        Index('idx_active_async', 'is_active', 'is_async'),
        Index('idx_name', 'name'),
        Index('idx_deleted_at', 'deleted_at'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Catálogo de pasos disponibles en el sistema'}
    )
