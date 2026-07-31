# Flask libraries
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

# App
from core import settings
from extensions import db

# Aux libraries
from urllib.parse import quote_plus

from utils import get_secret

def create_app() -> Flask:
    app = Flask(__name__)

    # Note: With Pydantic Settings, we don't use app.config.from_object()
    # Instead, we access settings directly as a singleton
    # But we can still copy some values to app.config if needed for Flask compatibility
    app.config['FLASK_ENV'] = settings.FLASK_ENV
    app.config['PROJECT_ID'] = settings.GOOGLE_CLOUD_PROJECT

    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

    # Configuración para MySQL
    # settings.MYSQL_* are SECRET NAMES, we retrieve actual values from Secret Manager
    project_id = settings.GOOGLE_CLOUD_PROJECT
    DB_HOST = get_secret(settings.MYSQL_HOST, project_id)
    DB_PORT = get_secret(settings.MYSQL_PORT, project_id)
    DB_USER = get_secret(settings.MYSQL_USER, project_id)
    DB_PASSWORD = get_secret(settings.MYSQL_PASSWORD, project_id)
    DB_NAME = get_secret(settings.MYSQL_NAME, project_id)

    encoded_password = quote_plus(DB_PASSWORD)

    # Configuración de SQLAlchemy con binds
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

    # Pool de conexiones - Previene "MySQL server has gone away"
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,  # Verifica conexiones antes de usarlas
        'pool_recycle': 3600,   # Recicla conexiones cada hora (3600 segundos)
        'pool_size': 10,        # Número de conexiones en el pool
        'max_overflow': 20,     # Conexiones adicionales permitidas
        'pool_timeout': 30,     # Timeout para obtener conexión del pool
    }

    # Desactiva modificaciones de seguimiento (mejora performance)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializa la única instancia de SQLAlchemy
    db.init_app(app)

    # Init the app routes
    from routes import init_app_routes
    init_app_routes(app)

    return app