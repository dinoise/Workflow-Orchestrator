"""
Pytest Configuration and Shared Fixtures

This file contains shared fixtures that can be used across all tests.
"""
import pytest
import sys
from pathlib import Path

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir))

from core.config import Settings
from workflows.context import ExecutionContext, StepResult


# ==================== Configuration Fixtures ====================

@pytest.fixture
def test_settings():
    """
    Create test settings instance.

    Returns settings configured for testing environment.
    """
    return Settings(
        FLASK_ENV="dev",
        GOOGLE_CLOUD_PROJECT="test-project",
        LOG_LEVEL="DEBUG",
        MYSQL_IP_PRIVATE="test_ip_private",
        MYSQL_IP_PUBLIC="test_ip_public",
        MYSQL_PORT="test_port",
        MYSQL_USR_MK_WORKFLOWS_DEV="test_user",
        MYSQL_PASS_MK_WORKFLOWS_DEV="test_pass",
        MYSQL_DB_WORKFLOWS_DEV="test_db",
        MYSQL_USR_MK_WORKFLOWS_PROD="test_user_prod",
        MYSQL_PASS_MK_WORKFLOWS_PROD="test_pass_prod",
        MYSQL_DB_WORKFLOWS_PROD="test_db_prod"
    )


@pytest.fixture
def app(test_settings, monkeypatch):
    """
    Create Flask app for testing.

    Patches settings to use test configuration.
    """
    # Patch settings before importing create_app
    monkeypatch.setattr('core.config.settings', test_settings)

    from __init__ import create_app

    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # In-memory DB for tests

    return app


@pytest.fixture
def client(app):
    """
    Create test client for making HTTP requests.

    Usage:
        def test_endpoint(client):
            response = client.get('/api/workflows')
            assert response.status_code == 200
    """
    return app.test_client()


@pytest.fixture
def app_context(app):
    """
    Create Flask application context.

    Useful for testing code that requires app context.
    """
    with app.app_context():
        yield app


# ==================== Workflow Fixtures ====================

@pytest.fixture
def execution_context():
    """
    Create a basic ExecutionContext for testing.

    Returns:
        ExecutionContext with default test values
    """
    return ExecutionContext(
        execution_id=1,
        workflow_id=1,
        total_steps=5,
        input_data={"test_key": "test_value"}
    )


@pytest.fixture
def step_config():
    """
    Create a basic step configuration for testing.

    Returns:
        Dict with step configuration
    """
    return {
        'step_id': 1,
        'step_order': 1,
        'name': 'Test Step'
    }


@pytest.fixture
def workflow_step():
    """
    Create a basic workflow step for testing.

    Returns:
        Dict with workflow step data
    """
    return {
        'id': 1,
        'workflow_id': 1,
        'step_order': 1,
        'n8n_workflow_url': 'http://test-n8n.com/webhook/test',
        'timeout': 30,
        'retry_count': 3
    }


@pytest.fixture
def successful_step_result():
    """
    Create a successful StepResult for testing.

    Returns:
        StepResult with success=True
    """
    return StepResult(
        success=True,
        execution_time_ms=1000,
        output_data={"result": "success"},
        should_continue=True
    )


@pytest.fixture
def failed_step_result():
    """
    Create a failed StepResult for testing.

    Returns:
        StepResult with success=False
    """
    return StepResult(
        success=False,
        execution_time_ms=500,
        error_message="Test error",
        should_continue=False
    )


# ==================== Mock Fixtures ====================

@pytest.fixture
def mock_workflow_service(mocker):
    """
    Create a mocked WorkflowServiceV2 instance.

    This fixture mocks the WorkflowServiceV2 class so that when instantiated,
    it returns a mock object with pre-configured methods.

    Usage:
        def test_something(mock_workflow_service):
            # The mock is already configured as an instance
            mock_workflow_service.get_workflow_by_id.return_value = {...}
    """
    # Create a mock instance
    mock_instance = mocker.MagicMock()

    # Default mock responses for common methods
    mock_instance.get_workflow_id.return_value = {'id': 1}
    mock_instance.get_workflow_total_steps.return_value = {'total_steps': 3}
    mock_instance.get_workflow_steps_order.return_value = [
        {'step_id': 1, 'step_order': 1},
        {'step_id': 2, 'step_order': 2},
        {'step_id': 3, 'step_order': 3}
    ]

    # Patch the class to return our mock instance when instantiated
    mock_class = mocker.patch('controllers.workflow_controller.WorkflowServiceV2')
    mock_class.return_value = mock_instance

    return mock_instance


@pytest.fixture
def mock_requests(mocker):
    """
    Create a mocked requests library.

    Usage:
        def test_http_request(mock_requests):
            mock_requests.post.return_value.json.return_value = {'success': True}
    """
    return mocker.patch('requests')


# ==================== Database Fixtures ====================

@pytest.fixture
def db_session(app_context):
    """
    Create a database session for testing.

    Creates tables, yields session, then rolls back and drops tables.
    """
    from extensions import db

    # Create all tables
    db.create_all()

    # Yield session for test
    yield db.session

    # Cleanup
    db.session.remove()
    db.drop_all()


# ==================== Pytest Configuration ====================

def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "api: mark test as an API test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
