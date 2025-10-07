"""
Configuration Module

Uses Pydantic BaseSettings for:
- Automatic environment variable loading
- Type validation
- Clear documentation of required variables
- Computed fields for derived values

Note: MySQL variables (MYSQL_IP_PRIVATE, MYSQL_PORT, etc.) are SECRET NAMES
that reference Google Cloud Secret Manager, not actual values.
"""
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """
    Application configuration with automatic environment variable loading.

    All MySQL_* variables are SECRET NAMES for Google Cloud Secret Manager.
    The actual secret values are retrieved at runtime via Secret Manager API.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,  # Mantener case-sensitive para nombres de secretos
        extra="ignore"  # Ignorar variables extra en .env
    )

    # ==================== Flask Configuration ====================
    FLASK_ENV: Literal["dev", "prod"] = Field(
        default="dev",
        description="Flask environment (dev or prod)"
    )

    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level for the application"
    )

    # ==================== Google Cloud Configuration ====================
    GOOGLE_CLOUD_PROJECT: str | None = Field(
        default=None,
        description="Google Cloud Project ID"
    )

    CLOUD_VAR: str | None = Field(
        default=None,
        description="Variable defined in Cloud Run to detect if running in cloud"
    )

    # ==================== MySQL Secret Names (Google Cloud Secret Manager) ====================
    # IMPORTANT: These are SECRET NAMES, not actual values
    # They reference secrets stored in Google Cloud Secret Manager
    # Defaults are provided to avoid needing them in .env

    MYSQL_IP_PRIVATE: str = Field(
        default="MYSQL_IP_PRIVATE",
        description="Secret name for private MySQL IP (used in Cloud Run)"
    )

    MYSQL_IP_PUBLIC: str = Field(
        default="MYSQL_IP_PUBLIC",
        description="Secret name for public MySQL IP (used in local development)"
    )

    MYSQL_PORT: str = Field(
        default="MYSQL_PORT",
        description="Secret name for MySQL port"
    )

    MYSQL_USR_MK_WORKFLOWS_DEV: str = Field(
        default="MYSQL_USR_MK_WORKFLOWS_DEV",
        description="Secret name for MySQL user in DEV environment"
    )

    MYSQL_PASS_MK_WORKFLOWS_DEV: str = Field(
        default="MYSQL_PASS_MK_WORKFLOWS_DEV",
        description="Secret name for MySQL password in DEV environment"
    )

    MYSQL_DB_WORKFLOWS_DEV: str = Field(
        default="MYSQL_DB_WORKFLOWS_DEV",
        description="Secret name for MySQL database name in DEV environment"
    )

    MYSQL_USR_MK_WORKFLOWS_PROD: str = Field(
        default="MYSQL_USR_MK_WORKFLOWS_PROD",
        description="Secret name for MySQL user in PROD environment"
    )

    MYSQL_PASS_MK_WORKFLOWS_PROD: str = Field(
        default="MYSQL_PASS_MK_WORKFLOWS_PROD",
        description="Secret name for MySQL password in PROD environment"
    )

    MYSQL_DB_WORKFLOWS_PROD: str = Field(
        default="MYSQL_DB_WORKFLOWS_PROD",
        description="Secret name for MySQL database name in PROD environment"
    )

    # ==================== Computed Properties ====================

    @computed_field
    @property
    def IS_LOCAL(self) -> bool:
        """
        Detect if running in local environment.

        Returns:
            True if running locally (CLOUD_VAR is not set)
            False if running in Cloud Run (CLOUD_VAR is set)
        """
        return self.CLOUD_VAR is None

    @computed_field
    @property
    def IS_NOT_LOCAL(self) -> bool:
        """
        Detect if running in cloud environment (opposite of IS_LOCAL).

        Returns:
            True if running in Cloud Run
            False if running locally
        """
        return not self.IS_LOCAL

    @computed_field
    @property
    def MYSQL_HOST(self) -> str:
        """
        Get MySQL host secret name based on environment.

        Returns:
            Secret name for private IP if in cloud, public IP if local (dev only)
            Always private IP for prod
        """
        if self.FLASK_ENV == "prod":
            return self.MYSQL_IP_PRIVATE

        # Dev environment: use public IP if local, private IP if in cloud
        return self.MYSQL_IP_PUBLIC if self.IS_LOCAL else self.MYSQL_IP_PRIVATE

    @computed_field
    @property
    def MYSQL_USER(self) -> str:
        """
        Get MySQL user secret name based on environment.

        Returns:
            Secret name for PROD user if prod environment
            Secret name for DEV user if dev environment
        """
        return (self.MYSQL_USR_MK_WORKFLOWS_PROD
                if self.FLASK_ENV == "prod"
                else self.MYSQL_USR_MK_WORKFLOWS_DEV)

    @computed_field
    @property
    def MYSQL_PASSWORD(self) -> str:
        """
        Get MySQL password secret name based on environment.

        Returns:
            Secret name for PROD password if prod environment
            Secret name for DEV password if dev environment
        """
        return (self.MYSQL_PASS_MK_WORKFLOWS_PROD
                if self.FLASK_ENV == "prod"
                else self.MYSQL_PASS_MK_WORKFLOWS_DEV)

    @computed_field
    @property
    def MYSQL_NAME(self) -> str:
        """
        Get MySQL database name secret name based on environment.

        Returns:
            Secret name for PROD database if prod environment
            Secret name for DEV database if dev environment
        """
        return (self.MYSQL_DB_WORKFLOWS_PROD
                if self.FLASK_ENV == "prod"
                else self.MYSQL_DB_WORKFLOWS_DEV)


# ==================== Singleton Instance ====================
# Create single instance to be imported throughout the application
settings = Settings()

# Log configuration on load
print(f"🔧 Configuration loaded:")
print(f"   └─ Environment: {settings.FLASK_ENV}")
print(f"   └─ Location: {'Local' if settings.IS_LOCAL else 'Cloud Run'}")
print(f"   └─ Project ID: {settings.GOOGLE_CLOUD_PROJECT or 'Not set'}")
print(f"   └─ MySQL Host Secret: {settings.MYSQL_HOST}")
print(f"   └─ MySQL User Secret: {settings.MYSQL_USER}")
print(f"   └─ MySQL DB Secret: {settings.MYSQL_NAME}")
