# config.py
from os import getenv
from dotenv import load_dotenv
from typing import Type, Union

load_dotenv()  # take environment variables

class Config:
    """Configuraciones comunes"""
    FLASK_ENV: str = getenv("FLASK_ENV", "dev")
    PROJECT_ID: str | None = getenv("GOOGLE_CLOUD_PROJECT")
    
class DevelopmentConfig(Config):
    """Configurations for development"""

    # Dectect if we are in local (CLOUD_VAR is a variable defined in Cloud Run)
    IS_NOT_LOCAL: bool = getenv("CLOUD_VAR") is not None
    
    # Configuration for MySQL
    MYSQL_HOST: str = "MYSQL_IP_PRIVATE" if IS_NOT_LOCAL else "MYSQL_IP_PUBLIC"
    MYSQL_PORT: str = "MYSQL_PORT"
    MYSQL_USER: str = "MYSQL_USR_MK_WORKFLOWS_DEV"
    MYSQL_PASSWORD: str = "MYSQL_PASS_MK_WORKFLOWS_DEV"
    MYSQL_NAME: str = "MYSQL_DB_WORKFLOWS_DEV"

class ProductionConfig(Config):
    """Configurations for production"""

    # Configuration for MySQL
    MYSQL_HOST: str = "MYSQL_IP_PRIVATE"
    MYSQL_PORT: str = "MYSQL_PORT"
    MYSQL_USER: str = "MYSQL_USR_MK_WORKFLOWS_PROD"
    MYSQL_PASSWORD: str = "MYSQL_PASS_MK_WORKFLOWS_PROD"
    MYSQL_NAME: str = "MYSQL_DB_WORKFLOWS_PROD"

ConfigType = Union[Type[DevelopmentConfig], Type[ProductionConfig]]

# Dictionary con tipo explícito
config_by_name: dict[str, ConfigType] = {
    'dev': DevelopmentConfig,
    'prod': ProductionConfig
}

# Uso con tipo definido
config_name: str | None = getenv("ENV", "dev")
print(f"ENV {config_name}")

current_config: ConfigType = config_by_name[config_name]