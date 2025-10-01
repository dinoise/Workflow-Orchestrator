# Flask libraries
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.middleware.proxy_fix import ProxyFix

# App
from config import current_config

# Aux libraries
from urllib.parse import quote_plus

from utils import get_secret

# Solo una instancia de SQLAlchemy
db = SQLAlchemy()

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

    # Inicializa la única instancia de SQLAlchemy
    db.init_app(app)

    # Init the app routes
    from routes import init_app_routes
    init_app_routes(app)

    return app