# Flask libraries
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

# App
from config import current_config
from extensions import db

# Aux libraries
from urllib.parse import quote_plus

from utils import get_secret

def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object( current_config )

    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

        # Configuración para MySQL
    DB_HOST = get_secret( app.config.get("MYSQL_HOST") )
    DB_PORT = get_secret( app.config.get("MYSQL_PORT") )
    DB_USER = get_secret( app.config.get("MYSQL_USER") )
    DB_PASSWORD = get_secret( app.config.get("MYSQL_PASSWORD") )
    DB_NAME = get_secret( app.config.get("MYSQL_NAME") )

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