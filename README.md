# Maxikash - Workflow Management Service

## 📋 Descripción

Sistema de gestión y ejecución de workflows para el ecosistema Maxikash. Implementa una arquitectura modular y extensible basada en principios SOLID para la orquestación de flujos de trabajo con integración a n8n.

**Proyecto Privado - Uso Corporativo Interno**

---

## 🚀 Instalación y Setup Local

### Prerrequisitos

- **Python**: 3.11 o superior
- **MySQL**: 8.0 o superior
- **n8n**: Instancia activa (desarrollo o producción)
- **Git**: Para clonar el repositorio

### 1. Clonar el Repositorio

```bash
# Clonar desde repositorio corporativo
git clone <URL_REPO_CORPORATIVO>
cd mk-srv-workflow-management
```

### 2. Crear Entorno Virtual

```bash
# Crear virtual environment
python3 -m venv venv

# Activar virtual environment
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. Instalar Dependencias

```bash
# Actualizar pip
pip install --upgrade pip

# Instalar dependencias
pip install -r requirements.txt

# Si no existe requirements.txt, instalar manualmente:
pip install flask flask-sqlalchemy flask-cors pymysql requests python-dotenv
```

### 4. Configurar Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```bash
# Copiar template de ejemplo
cp .env.example .env

# Editar con tus credenciales locales
nano .env
```

**Contenido del `.env`:**

```env
# Flask Configuration
FLASK_ENV=dev

# Logging
LOG_LEVEL=DEBUG
```


### 5. Ejecutar el Servidor

**Desarrollo (Flask built-in server):**
```bash
python app/main.py
```

---

## 🧪 Testing

### Ejecutar Tests

```bash
# Activar virtual environment
source venv/bin/activate

# Ejecutar todos los tests
pytest

# Ejecutar con salida verbose
pytest -v

# Ejecutar solo tests unitarios
pytest tests/unit -v

# Ejecutar solo tests de integración
pytest tests/integration -v

# Ejecutar solo tests de API
pytest tests/api -v

# Ejecutar con coverage
pytest --cov=app --cov-report=html --cov-report=term

# Abrir reporte de coverage en navegador
open htmlcov/index.html
```

### Estructura de Tests

```
tests/
├── conftest.py              # Fixtures compartidas y configuración
├── unit/                    # Tests unitarios (rápidos, aislados)
│   ├── test_context.py      # Tests de ExecutionContext y StepResult
│   ├── test_executor.py     # Tests de WorkflowExecutor
│   └── test_http_action.py  # Tests de HTTPStepAction
├── integration/             # Tests de integración (múltiples componentes)
│   └── test_workflow_execution.py
└── api/                     # Tests de endpoints HTTP
    └── test_workflow_endpoints.py
```

### Tipos de Tests

#### Unit Tests (`tests/unit/`)
**Propósito:** Testear componentes individuales de forma aislada.

**Características:**
- ⚡ Rápidos (< 1s cada uno)
- 🔒 Aislados (no tocan DB real, no hacen HTTP requests)
- 🎯 Específicos (una clase/función por test)

**Ejemplo:**
```python
def test_progress_percentage_calculation(execution_context):
    context = ExecutionContext(
        execution_id=1,
        workflow_id=1,
        total_steps=4,
        input_data={}
    )

    context.increment_completed()
    assert context.progress_percentage == 25.0
```

#### Integration Tests (`tests/integration/`)
**Propósito:** Testear interacción entre múltiples componentes.

**Características:**
- 🐌 Más lentos que unit tests
- 🔗 Testean múltiples componentes juntos
- 💾 Usan mocks parciales

**Ejemplo:**
```python
def test_full_workflow_execution_success(mocker):
    # Mock solo las partes externas (DB, HTTP)
    mock_service = Mock()
    mock_requests = mocker.patch('requests.post')

    # Usa componentes reales
    executor = WorkflowExecutor(service=mock_service)
    executor.execute(context, steps_order)

    # Verifica comportamiento end-to-end
    assert context.completed_steps == 3
```

#### API Tests (`tests/api/`)
**Propósito:** Testear endpoints HTTP.

**Características:**
- 🌐 Testean la capa HTTP completa
- 📝 Verifican status codes, headers, response format
- 🔐 Pueden testear autenticación

**Ejemplo:**
```python
def test_init_flow_success(client, mock_workflow_service):
    response = client.post(
        '/api/trigger-workflow',
        json={'data': 'test', 'id_oferta': 'test-123'},
        headers={'Content-Type': 'application/json'}
    )

    assert response.status_code == 202
    assert 'execution_id' in response.json
```

### Fixtures Disponibles

Las fixtures están definidas en `tests/conftest.py`:

```python
# Configuración
test_settings              # Settings de prueba
app                        # Flask app para testing
client                     # Test client HTTP

# Workflows
execution_context          # ExecutionContext básico
successful_step_result     # StepResult exitoso
failed_step_result         # StepResult fallido

# Mocks
mock_workflow_service      # WorkflowService mockeado
mock_requests              # requests library mockeado
```

### Ejecutar Tests por Marker

```bash
# Solo unit tests
pytest -m unit

# Solo integration tests
pytest -m integration

# Solo API tests
pytest -m api

# Excluir slow tests
pytest -m "not slow"
```

### Coverage Objetivo

- 🎯 **Unit tests**: >80%
- 🎯 **Integration tests**: >60%
- 🎯 **API tests**: >70%
- 🎯 **Overall**: >75%

### Mejores Prácticas

✅ **DO:**
- Tests independientes (cada test puede ejecutarse solo)
- Nombres descriptivos (`test_workflow_stops_on_step_failure`)
- Estructura Arrange-Act-Assert
- Un concepto por test
- Usar fixtures para reutilizar setup
- Mockear dependencias externas (DB, HTTP, filesystem)

❌ **DON'T:**
- Tests que dependen de otros
- Hardcodear valores mágicos
- Tests muy largos (partir en varios)
- Modificar estado global
- Ignorar tests que fallan

### Solución de Problemas

**Tests no se descubren:**
```bash
pytest --collect-only
```

**Import errors:**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)/app"
pytest
```

**Ver más información:**
```bash
pytest -vv --tb=short
```

Para más detalles, ver [`TESTING_AND_ARCHITECTURE_GUIDE.md`](TESTING_AND_ARCHITECTURE_GUIDE.md).

---

## 📁 Estructura del Proyecto

```
mk-srv-workflow-management/
├── app/
│   ├── controllers/              # HTTP endpoints
│   │   └── workflow_controller.py
│   ├── models/                   # SQLAlchemy models
│   │   ├── workflows.py
│   │   ├── workflow_executions.py
│   │   ├── step_executions.py
│   │   └── step_execution_logs.py
│   ├── services/                 # Business logic
│   │   └── workflow_service.py
│   ├── workflows/                # ⭐ Nueva arquitectura modular
│   │   ├── context.py            # ExecutionContext, StepResult
│   │   ├── executor.py           # WorkflowExecutor
│   │   ├── step_executor.py      # StepExecutor
│   │   ├── actions/              # Strategy pattern
│   │   │   ├── base_action.py
│   │   │   └── http_action.py
│   │   └── handlers/             # Handlers especializados
│   │       ├── error_handler.py
│   │       └── progress_handler.py
│   ├── routes/                   # Flask blueprints
│   │   └── workflow_routes.py
│   ├── static/                   # Frontend assets
│   │   └── js/
│   │       └── execution_detail.js
│   ├── templates/                # HTML templates
│   │   └── execution_detail.html
│   ├── utils/                    # Utilities
│   ├── extensions.py             # Flask extensions (SQLAlchemy, etc.)
│   └── main.py                   # Application entry point
├── db/                           # Database scripts
│   └── schema.sql
├── tests/                        # ⭐ Suite completa de tests
│   ├── conftest.py               # Fixtures compartidas
│   ├── unit/                     # Tests unitarios (33 tests)
│   │   ├── test_context.py       # ExecutionContext, StepResult
│   │   ├── test_executor.py      # WorkflowExecutor
│   │   └── test_http_action.py   # HTTPStepAction
│   ├── integration/              # Tests de integración
│   │   └── test_workflow_execution.py
│   └── api/                      # Tests de endpoints HTTP
│       └── test_workflow_endpoints.py
├── venv/                         # Virtual environment (no commitar)
├── .env                          # Variables de entorno (no commitar)
├── .env.example                  # Template de variables
├── .gitignore
├── pytest.ini                    # Configuración de pytest
├── requirements.txt              # Dependencias Python
├── TESTING_AND_ARCHITECTURE_GUIDE.md  # Guía completa de testing
└── README.md                     # Este archivo
```

---

## 🏗️ Arquitectura de Workflows

### Componentes Principales

```
workflows/
├── context.py              # ExecutionContext y StepResult
├── executor.py             # WorkflowExecutor (orquestador principal)
├── step_executor.py        # StepExecutor (ejecuta steps individuales)
├── actions/                # Strategy Pattern para tipos de steps
│   ├── base_action.py      # BaseStepAction (interfaz abstracta)
│   └── http_action.py      # HTTPStepAction (implementación HTTP/n8n)
└── handlers/               # Handlers especializados
    ├── progress_handler.py # ProgressHandler (seguimiento de progreso)
    └── error_handler.py    # WorkflowErrorHandler (manejo de errores)
```

### Diagramas de Flujo

#### 1. Flujo de Ejecución General

```mermaid
graph TD
    A[Client Request] -->|POST /init_flow| B[WorkflowController]
    B -->|Create Execution| C[WorkflowService]
    C -->|Create Step Executions| D[Database]
    B -->|Start Background Thread| E[execute_workflow_sync]
    E -->|Create Context| F[ExecutionContext]
    E -->|Delegate| G[WorkflowExecutor]
    G -->|Iterate Steps| H[StepExecutor]
    H -->|Create Action| I[HTTPStepAction]
    I -->|Execute HTTP Request| J[n8n Workflow]
    J -->|Response| I
    I -->|Return Result| H
    H -->|Success?| K{Result}
    K -->|Yes| L[ProgressHandler]
    K -->|No| M[ErrorHandler]
    L -->|Update| D
    M -->|Update| D
    G -->|All Steps Done| N[Finalize Success]
    N -->|Update Status| D

    style A fill:#e1f5ff
    style B fill:#fff4e1
    style G fill:#e8f5e9
    style H fill:#f3e5f5
    style I fill:#fce4ec
    style L fill:#e8f5e9
    style M fill:#ffebee
```

#### 2. Flujo Detallado de Ejecución de un Step

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant SE as StepExecutor
    participant WS as WorkflowService
    participant AC as HTTPStepAction
    participant N8N as n8n Workflow
    participant PH as ProgressHandler
    participant EH as ErrorHandler
    participant DB as Database

    WE->>SE: execute_step(context, step_config)
    SE->>WS: update_step_execution(status='running')
    WS->>DB: UPDATE step_executions

    SE->>WS: get_workflow_step_by_id(step_id)
    WS->>DB: SELECT workflow_steps
    DB-->>WS: step data
    WS-->>SE: workflow_step

    SE->>SE: _create_action(step_config, workflow_step)
    SE->>AC: validate()

    alt Validation Fails
        AC-->>SE: (False, error_message)
        SE-->>WE: StepResult(success=False)
    else Validation Success
        AC-->>SE: (True, None)
        SE->>AC: execute(context)
        AC->>N8N: POST request with input_data

        alt HTTP Success
            N8N-->>AC: 200 OK + response_data
            AC-->>SE: StepResult(success=True, output_data)
            SE->>PH: handle_step_success(context, step_result)
            PH->>WS: update_step_execution(status='success')
            WS->>DB: UPDATE step_executions
            PH->>WS: create_step_execution_log(level='info')
            WS->>DB: INSERT step_execution_logs
            PH->>WS: update_workflow_execution(progress)
            WS->>DB: UPDATE workflow_executions
            PH-->>SE: void
        else HTTP Error
            N8N-->>AC: 4xx/5xx Error
            AC-->>SE: StepResult(success=False, error_message)
            SE->>EH: handle_step_failure(context, step_result)
            EH->>WS: update_step_execution(status='failed')
            WS->>DB: UPDATE step_executions
            EH->>WS: create_step_execution_log(level='error')
            WS->>DB: INSERT step_execution_logs
            EH->>WS: cancel_remaining_steps()
            WS->>DB: UPDATE step_executions
            EH->>WS: update_workflow_execution(status='failed')
            WS->>DB: UPDATE workflow_executions
            EH-->>SE: void
        end

        SE-->>WE: StepResult
    end
```

#### 3. Flujo de Actualización en Tiempo Real (SSE)

```mermaid
sequenceDiagram
    participant FE as Frontend (Browser)
    participant C as WorkflowController
    participant WS as WorkflowService
    participant DB as Database
    participant BG as Background Thread

    FE->>C: GET /stream_execution/{execution_id}
    C->>C: generate() - Start SSE Stream

    loop Every 0.5 seconds (max 100 iterations)
        C->>WS: get_execution_status_updates(execution_id)
        WS->>DB: SELECT execution + steps (READ COMMITTED)
        DB-->>WS: execution data
        WS-->>C: {execution, steps}

        C->>C: Calculate steps_hash

        alt Steps Changed or First Iteration
            C->>FE: data: {execution, steps}\n\n
            Note over FE: Update UI with new data
        else No Changes
            C->>FE: : heartbeat\n\n
            Note over FE: Keep connection alive
        end

        alt Execution Finished
            C->>FE: data: {status: 'finished'}\n\n
            C->>C: Break loop
        end

        alt Client Disconnected
            FE->>C: Connection closed
            C->>C: GeneratorExit - Break loop
        end
    end

    Note over BG: Background thread updates DB
    BG->>DB: UPDATE step_executions
    Note over DB: Changes detected by next iteration
```

#### 4. Diagrama de Clases (Simplificado)

```mermaid
classDiagram
    class ExecutionContext {
        +int execution_id
        +int workflow_id
        +int total_steps
        +dict input_data
        +int completed_steps
        +int failed_steps
        +int skipped_steps
        +int current_step_order
        +progress_percentage() float
        +increment_completed()
        +increment_failed()
        +increment_skipped()
        +get_summary() dict
    }

    class StepResult {
        +bool success
        +int execution_time_ms
        +dict output_data
        +str error_message
        +bool should_continue
    }

    class WorkflowExecutor {
        -WorkflowService service
        -StepExecutor step_executor
        -ProgressHandler progress_handler
        -WorkflowErrorHandler error_handler
        +execute(context, steps_order)
        -_finalize_success(context)
    }

    class StepExecutor {
        -WorkflowService service
        -ProgressHandler progress_handler
        -WorkflowErrorHandler error_handler
        +execute_step(context, step_config) StepResult
        -_create_action(step_config, workflow_step) BaseStepAction
    }

    class BaseStepAction {
        <<abstract>>
        #dict step_config
        #int step_id
        #int step_order
        #str step_name
        +execute(context)* StepResult
        +validate() tuple
    }

    class HTTPStepAction {
        -str n8n_workflow_url
        -int timeout
        +execute(context) StepResult
        +validate() tuple
    }

    class ProgressHandler {
        -WorkflowService service
        +handle_step_success(context, step_order, step_result)
        +finalize_workflow(context)
    }

    class WorkflowErrorHandler {
        -WorkflowService service
        +handle_step_failure(context, step_order, step_result)
        +handle_unexpected_error(context, error, step_order)
    }

    WorkflowExecutor --> StepExecutor
    WorkflowExecutor --> ProgressHandler
    WorkflowExecutor --> WorkflowErrorHandler
    WorkflowExecutor --> ExecutionContext

    StepExecutor --> BaseStepAction
    StepExecutor --> ProgressHandler
    StepExecutor --> WorkflowErrorHandler
    StepExecutor --> ExecutionContext
    StepExecutor --> StepResult

    BaseStepAction <|-- HTTPStepAction
    BaseStepAction --> ExecutionContext
    BaseStepAction --> StepResult

    ProgressHandler --> ExecutionContext
    WorkflowErrorHandler --> ExecutionContext
```


## 🎯 Componentes Detallados

### 1. `ExecutionContext`

Encapsula **todo el estado** de una ejecución de workflow.

**Responsabilidades:**
- Almacenar contadores (completed, failed, skipped)
- Calcular progreso automáticamente
- Proveer métodos helper (increment_completed, etc.)

**Ejemplo:**
```python
context = ExecutionContext(
    execution_id=123,
    workflow_id=1,
    total_steps=5,
    input_data={"user_id": "abc"}
)

context.increment_completed()
print(context.progress_percentage)  # 20.0
```

### 2. `WorkflowExecutor`

Orquestador principal que coordina la ejecución de todos los steps.

**Responsabilidades:**
- Iterar sobre los steps en orden
- Delegar ejecución a StepExecutor
- Manejar errores a nivel de workflow
- Finalizar workflow

**Ejemplo:**
```python
executor = WorkflowExecutor()
executor.execute(context, steps_order)
```

### 3. `StepExecutor`

Ejecuta un step individual.

**Responsabilidades:**
- Actualizar status del step a 'running'
- Obtener configuración del step
- Crear instancia de Action apropiada
- Ejecutar action y manejar resultado

### 4. `BaseStepAction` (Strategy Pattern)

Interfaz abstracta para todos los tipos de steps.

**Implementaciones actuales:**
- `HTTPStepAction`: POST requests a n8n workflows

**Implementaciones futuras:**
- `ConditionalStepAction`: Steps condicionales
- `ParallelStepAction`: Ejecución paralela de sub-steps
- `RetryStepAction`: Wrapper con retry logic

**Ejemplo de extensión:**
```python
class ConditionalStepAction(BaseStepAction):
    def execute(self, context: ExecutionContext) -> StepResult:
        # Evaluar condición
        if self.evaluate_condition(context):
            return self.execute_true_branch(context)
        else:
            return self.execute_false_branch(context)
```

### 5. `ProgressHandler`

Centraliza el seguimiento de progreso.

**Responsabilidades:**
- Actualizar step execution a 'success'
- Crear logs de éxito
- Actualizar workflow execution progress
- Finalizar workflow

### 6. `WorkflowErrorHandler`

Centraliza **todo** el manejo de errores (elimina duplicación).

**Responsabilidades:**
- Actualizar step execution a 'failed'
- Crear error logs
- Cancelar steps restantes
- Actualizar workflow execution a 'failed'

## 🚀 Uso

### Desde Controller (actual)

```python
from workflows import execute_workflow_sync

def _execute_workflow(app, workflow_id, execution_id, total_steps, steps_order, data):
    with app.app_context():
        execute_workflow_sync(
            workflow_id=workflow_id,
            execution_id=execution_id,
            total_steps=total_steps,
            steps_order=steps_order,
            input_data=data
        )
```

### Testing Unitario (ejemplo)

```python
def test_step_execution():
    # Mock service
    mock_service = Mock(WorkflowService)

    # Create context
    context = ExecutionContext(
        execution_id=1,
        workflow_id=1,
        total_steps=1,
        input_data={}
    )

    # Create executor
    executor = StepExecutor(service=mock_service)

    # Execute step
    result = executor.execute_step(context, step_config)

    # Assert
    assert result.success
    assert context.completed_steps == 1
```

## ✨ Beneficios

### Principios SOLID

- **S**ingle Responsibility: Cada clase tiene una responsabilidad
- **O**pen/Closed: Extensible sin modificar código existente
- **L**iskov Substitution: Actions son intercambiables
- **I**nterface Segregation: Interfaces específicas
- **D**ependency Inversion: Depende de abstracciones

---

## 📚 Referencias

### Documentación Interna
- Confluence: `Maxikash/Workflows`
- API Docs: `/api/docs` (cuando esté implementado)
- Postman Collection: `Maxikash Workflows API`

### Recursos Externos

**Arquitectura y Diseño:**
- **Design Patterns**: Strategy, Chain of Responsibility
- **SOLID Principles**: [Clean Code Blog](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html)
- **Python Type Hints**: [PEP 484](https://peps.python.org/pep-0484/)
- **Dataclasses**: [PEP 557](https://peps.python.org/pep-0557/)

**Frameworks y Librerías:**
- **Flask**: [Official Docs](https://flask.palletsprojects.com/)
- **SQLAlchemy**: [Official Docs](https://www.sqlalchemy.org/)
- **Pydantic**: [Official Docs](https://docs.pydantic.dev/)

**Testing:**
- **Pytest**: [Official Docs](https://docs.pytest.org/)
- **Pytest Best Practices**: [Good Practices](https://docs.pytest.org/en/stable/goodpractices.html)
- **Pytest-Flask**: [Documentation](https://pytest-flask.readthedocs.io/)
- **Pytest-Mock**: [Documentation](https://pytest-mock.readthedocs.io/)

