from extensions import db
from sqlalchemy import Index, Text
from datetime import datetime

class WorkflowTemplates(db.Model):
    """Model for the table workflow_templates"""
    __tablename__: str = 'workflow_templates'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    template_name = db.Column(db.String(100), nullable=False)
    template_description = db.Column(Text)
    template_category = db.Column(db.String(50), nullable=True)
    workflow_config = db.Column(db.JSON, nullable=False, comment='Configuración completa del flujo')
    variables = db.Column(db.JSON, comment='Variables configurables de la plantilla')
    is_default = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    version = db.Column(db.String(20), default='1.0.0')
    usage_count = db.Column(db.Integer, default=0, comment='Contador de uso de la plantilla')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = db.Column(db.String(100))

    __table_args__ = (
        # Índices únicos y de búsqueda
        db.UniqueConstraint('template_name', 'version', name='unq_template_name_version'),
        Index('idx_category_active', 'template_category', 'is_active'),
        Index('idx_default', 'is_default', 'is_active'),
        Index('idx_usage_count', 'usage_count'),
        Index('idx_created_at', 'created_at'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Plantillas reutilizables de flujos de trabajo'}
    )
