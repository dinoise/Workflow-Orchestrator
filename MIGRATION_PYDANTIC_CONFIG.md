# Migration: Config to Pydantic BaseSettings

## 📋 Resumen de Cambios

Se migró la configuración de un sistema basado en clases tradicionales a **Pydantic BaseSettings** para aprovechar:
- ✅ Validación automática de tipos
- ✅ Carga automática de variables de entorno
- ✅ Documentación clara de configuraciones requeridas
- ✅ Computed fields para valores derivados
- ✅ Mejor developer experience (autocompletado, type safety)

---

## 🔄 Cambios Realizados

### 1. `app/core/config.py`

**Antes:**
```python
from os import getenv

class DevelopmentConfig:
    MYSQL_HOST: str = "MYSQL_IP_PRIVATE" if IS_NOT_LOCAL else "MYSQL_IP_PUBLIC"
    MYSQL_PORT: str = "MYSQL_PORT"
    # ...

current_config = config_by_name[config_name]
```

**Después:**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MYSQL_IP_PRIVATE: str = Field(description="Secret name for private MySQL IP")
    MYSQL_IP_PUBLIC: str = Field(description="Secret name for public MySQL IP")

    @computed_field
    @property
    def MYSQL_HOST(self) -> str:
        # Lógica dinámica basada en ambiente
        return self.MYSQL_IP_PUBLIC if self.IS_LOCAL else self.MYSQL_IP_PRIVATE

settings = Settings()  # Singleton
```

### 2. `app/core/__init__.py`

**Antes:**
```python
from .config import current_config
```

**Después:**
```python
from .config import settings
```

### 3. `app/__init__.py`

**Antes:**
```python
from core import current_config

def create_app():
    app.config.from_object(current_config)
    DB_HOST = get_secret(app.config.get("MYSQL_HOST"))
```

**Después:**
```python
from core import settings

def create_app():
    app.config['FLASK_ENV'] = settings.FLASK_ENV
    DB_HOST = get_secret(settings.MYSQL_HOST)  # Acceso directo
```

### 4. `requirements.txt`

**Agregado:**
```txt
pydantic==2.10.5
pydantic-settings==2.7.1
```

---

## 🎯 Beneficios Específicos para este Proyecto

### 1. **Validación Temprana de Configuración**

**Antes:** Si faltaba una variable en `.env`, fallaba en runtime al intentar conectar a la DB.

**Ahora:** Si falta `MYSQL_IP_PRIVATE` en `.env`, la aplicación falla **inmediatamente al iniciar** con un mensaje claro:
```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
MYSQL_IP_PRIVATE
  Field required [type=missing, input_value={...}, input_type=dict]
```

### 2. **Type Safety con Nombres de Secretos**

```python
# IMPORTANTE: Estos son NOMBRES de secretos en Google Cloud Secret Manager
MYSQL_IP_PRIVATE: str  # "MYSQL_IP_PRIVATE"
MYSQL_PORT: str        # "MYSQL_PORT"
MYSQL_USER: str        # "MYSQL_USR_MK_WORKFLOWS_DEV"

# Los valores reales se obtienen después:
DB_HOST = get_secret(settings.MYSQL_HOST)  # Aquí se obtiene el valor real
```

### 3. **Computed Fields Dinámicos**

La lógica de selección de ambiente ahora es más clara:

```python
@computed_field
@property
def MYSQL_HOST(self) -> str:
    """Selecciona el secret name correcto según ambiente"""
    if self.FLASK_ENV == "prod":
        return self.MYSQL_IP_PRIVATE  # Siempre privada en prod

    # Dev: pública si local, privada si Cloud Run
    return self.MYSQL_IP_PUBLIC if self.IS_LOCAL else self.MYSQL_IP_PRIVATE
```

### 4. **Autocompletado en IDEs**

Ahora tu IDE autocompleta todos los campos:
```python
settings.MYSQL_  # IDE muestra: MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, etc.
settings.IS_LOCAL  # Boolean, el IDE lo sabe
```

### 5. **Logging Automático al Inicio**

Al iniciar la aplicación, verás:
```
🔧 Configuration loaded:
   └─ Environment: dev
   └─ Location: Local
   └─ Project ID: my-gcp-project
   └─ MySQL Host Secret: MYSQL_IP_PUBLIC
   └─ MySQL User Secret: MYSQL_USR_MK_WORKFLOWS_DEV
   └─ MySQL DB Secret: MYSQL_DB_WORKFLOWS_DEV
```

---

## 📦 Instalación

```bash
# Activar virtual environment
source venv/bin/activate

# Instalar nuevas dependencias
pip install -r requirements.txt

# O instalar manualmente
pip install pydantic==2.10.5 pydantic-settings==2.7.1
```

---

## 🧪 Testing

### Verificar que la configuración se carga correctamente:

```python
from core import settings

# Debería imprimir los valores
print(settings.FLASK_ENV)      # "dev" o "prod"
print(settings.IS_LOCAL)       # True o False
print(settings.MYSQL_HOST)     # "MYSQL_IP_PUBLIC" o "MYSQL_IP_PRIVATE"
```

### Testing con valores custom:

```python
from core.config import Settings

# Crear configuración de prueba
test_settings = Settings(
    FLASK_ENV="dev",
    MYSQL_IP_PRIVATE="test_private_secret",
    MYSQL_IP_PUBLIC="test_public_secret",
    MYSQL_PORT="3306",
    # ... otros campos requeridos
)

assert test_settings.MYSQL_HOST == "test_public_secret"  # Local por defecto
```

---

## 🚨 Breaking Changes

### ❌ Ya NO usar:
```python
from core import current_config
app.config.from_object(current_config)
app.config.get("MYSQL_HOST")
```

### ✅ Usar AHORA:
```python
from core import settings
settings.MYSQL_HOST
settings.FLASK_ENV
settings.IS_LOCAL
```

---

## 📝 Variables de Entorno Requeridas

Tu `.env` debe contener:

```env
# Flask
FLASK_ENV=dev  # o "prod"

# Google Cloud (opcional, se detecta automáticamente en Cloud Run)
GOOGLE_CLOUD_PROJECT=my-project-id
CLOUD_VAR=  # Definida automáticamente en Cloud Run

# MySQL Secret Names (IMPORTANTE: estos son nombres de secretos, no valores)
MYSQL_IP_PRIVATE=MYSQL_IP_PRIVATE
MYSQL_IP_PUBLIC=MYSQL_IP_PUBLIC
MYSQL_PORT=MYSQL_PORT
MYSQL_USR_MK_WORKFLOWS_DEV=MYSQL_USR_MK_WORKFLOWS_DEV
MYSQL_PASS_MK_WORKFLOWS_DEV=MYSQL_PASS_MK_WORKFLOWS_DEV
MYSQL_DB_WORKFLOWS_DEV=MYSQL_DB_WORKFLOWS_DEV
MYSQL_USR_MK_WORKFLOWS_PROD=MYSQL_USR_MK_WORKFLOWS_PROD
MYSQL_PASS_MK_WORKFLOWS_PROD=MYSQL_PASS_MK_WORKFLOWS_PROD
MYSQL_DB_WORKFLOWS_PROD=MYSQL_DB_WORKFLOWS_PROD
```

---

## 🔍 Troubleshooting

### Error: `pydantic_settings not found`

```bash
pip install pydantic-settings==2.7.1
```

### Error: `Field required` al iniciar

Significa que falta una variable en tu `.env`. Revisa el mensaje de error para ver cuál falta.

### Error: `settings has no attribute 'X'`

Asegúrate de que el campo esté definido en `Settings` class en `config.py`.

---

## 📚 Referencias

- [Pydantic Settings Docs](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Pydantic V2 Migration Guide](https://docs.pydantic.dev/latest/migration/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)

---

## ✅ Checklist de Migración

- [x] Actualizar `core/config.py` con Pydantic BaseSettings
- [x] Actualizar `core/__init__.py` para exportar `settings`
- [x] Actualizar `app/__init__.py` para usar `settings` en lugar de `current_config`
- [x] Agregar `pydantic` y `pydantic-settings` a `requirements.txt`
- [ ] Instalar dependencias: `pip install -r requirements.txt`
- [ ] Verificar que `.env` tenga todas las variables requeridas
- [ ] Probar la aplicación localmente
- [ ] Probar en Cloud Run (dev)
- [ ] Probar en Cloud Run (prod)

---

**Fecha de migración:** 2025-10-07
**Autor:** Hagv (con asistencia de Claude Code)
