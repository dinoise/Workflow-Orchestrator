from extensions import db
from sqlalchemy import Index, Text
from datetime import datetime

class Workflows(db.Model):
    """Model for the table workflows"""
    __tablename__: str = 'workflows'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(Text)
    version = db.Column(db.String(20), default='1.0.0')
    is_active = db.Column(db.Boolean, default=True)
    priority = db.Column(db.SmallInteger, default=5, comment='Prioridad del flujo (1-10, mayor = más prioritario)')
    max_execution_time_ms = db.Column(db.Integer, default=300000, comment='Tiempo máximo de ejecución en ms')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = db.Column(db.String(100))
    deleted_at = db.Column(db.TIMESTAMP, nullable=True, comment='Soft delete timestamp')

    __table_args__ = (
        # Índices para búsquedas frecuentes
        Index('idx_active_priority', 'is_active', 'priority'),
        Index('idx_name_active', 'name', 'is_active'),
        Index('idx_created_at', 'created_at'),
        Index('idx_deleted_at', 'deleted_at'),

        # Índice único para evitar nombres duplicados activos
        db.UniqueConstraint('name', 'version', 'deleted_at', name='unq_name_version_active'),

        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci', 'mysql_row_format': 'DYNAMIC', 'comment': 'Flujos de trabajo principales del sistema'}
    )
