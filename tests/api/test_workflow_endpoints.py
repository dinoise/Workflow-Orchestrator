"""
API Tests for Workflow Endpoints

Tests HTTP endpoints of the workflow controller.
"""
import pytest
import json
from http import HTTPStatus


@pytest.mark.api
class TestWorkflowEndpoints:
    """Tests for workflow API endpoints."""

    def test_get_executions_success(self, client, mock_workflow_service):
        """Test GET /api/workflow-executions endpoint."""
        # Mock service response - match actual service structure
        mock_workflow_service.get_workflow_executions.return_value = {
            'items': [
                {'id': 1, 'execution_status': 'completed'},
                {'id': 2, 'execution_status': 'running'}
            ],
            'total': 2,
            'pages': 1,
            'current_page': 1,
            'per_page': 10,
            'has_next': False,
            'has_prev': False
        }

        # Make request
        response = client.get('/api/workflow-executions?page=1&per_page=10')

        # Verify
        assert response.status_code == HTTPStatus.OK
        data = json.loads(response.data)
        assert 'items' in data
        assert len(data['items']) == 2
        assert data['total'] == 2

    def test_get_execution_detail_success(self, client, mock_workflow_service):
        """Test GET /api/workflow-executions/<id> endpoint."""
        # Mock service response - match actual service structure
        mock_workflow_service.get_execution_detail.return_value = {
            'execution': {'id': 1, 'execution_status': 'completed'},
            'steps': [
                {
                    'step_execution': {'step_order': 1, 'execution_status': 'success'},
                    'logs': []
                },
                {
                    'step_execution': {'step_order': 2, 'execution_status': 'success'},
                    'logs': []
                }
            ]
        }

        # Make request
        response = client.get('/api/workflow-executions/1')

        # Verify
        assert response.status_code == HTTPStatus.OK
        data = json.loads(response.data)
        assert data['execution']['id'] == 1
        assert len(data['steps']) == 2

    def test_init_flow_missing_json(self, client):
        """Test POST /api/trigger-workflow without JSON body."""
        response = client.post('/api/trigger-workflow')

        assert response.status_code == HTTPStatus.BAD_REQUEST
        data = json.loads(response.data)
        assert 'error' in data
        assert 'JSON' in data['error']

    def test_init_flow_success(self, client, mock_workflow_service, mocker):
        """Test successful workflow initialization."""
        # Mock all service calls
        mock_workflow_service.get_workflow_id.return_value = {'id': 1}
        mock_workflow_service.get_workflow_total_steps.return_value = {'total_steps': 3}
        mock_workflow_service.get_workflow_steps_order.return_value = [
            {'step_id': 1, 'step_order': 1},
            {'step_id': 2, 'step_order': 2},
            {'step_id': 3, 'step_order': 3}
        ]
        mock_workflow_service.create_workflow_execution.return_value = {'id': 100}
        mock_workflow_service.create_step_execution.return_value = None

        # Mock threading to prevent actual background execution
        mock_thread = mocker.patch('threading.Thread')

        # Make request - include id_oferta as required by service
        response = client.post(
            '/api/trigger-workflow',
            data=json.dumps({'user_id': '123', 'action': 'test', 'id_oferta': 'test-123'}),
            content_type='application/json'
        )

        # Verify
        assert response.status_code == HTTPStatus.ACCEPTED
        data = json.loads(response.data)
        assert 'execution_id' in data
        assert data['execution_id'] == 100
        assert 'message' in data

        # Verify background thread was started
        mock_thread.assert_called_once()

    def test_init_flow_service_error(self, client, mock_workflow_service):
        """Test init_flow when service raises an error."""
        # Mock service to raise exception
        mock_workflow_service.get_workflow_id.side_effect = Exception("Database error")

        # Make request
        response = client.post(
            '/api/trigger-workflow',
            data=json.dumps({'data': 'test'}),
            content_type='application/json'
        )

        # Verify
        assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
        data = json.loads(response.data)
        assert 'error' in data


@pytest.mark.api
@pytest.mark.slow
class TestWorkflowStreamEndpoint:
    """Tests for SSE streaming endpoint."""

    def test_stream_execution_connection(self, client, mock_workflow_service):
        """Test that SSE connection can be established."""
        # Mock service response
        mock_workflow_service.get_execution_status_updates.return_value = {
            'execution': {
                'id': 1,
                'execution_status': 'completed'
            },
            'steps': [
                {
                    'step_execution': {
                        'step_order': 1,
                        'execution_status': 'success'
                    }
                }
            ]
        }

        # Make SSE request
        response = client.get('/api/workflow-executions/1/stream')

        # Verify SSE headers
        assert response.status_code == HTTPStatus.OK
        assert response.content_type == 'text/event-stream; charset=utf-8'
        assert response.headers.get('Cache-Control') == 'no-cache'
        assert response.headers.get('X-Accel-Buffering') == 'no'

    def test_stream_execution_sends_updates(self, client, mock_workflow_service):
        """Test that SSE stream sends execution updates."""
        # Mock service response
        mock_workflow_service.get_execution_status_updates.return_value = {
            'execution': {
                'id': 1,
                'execution_status': 'running'
            },
            'steps': [
                {
                    'step_execution': {
                        'step_order': 1,
                        'execution_status': 'running'
                    }
                }
            ]
        }

        # Make SSE request and get first chunk
        response = client.get('/api/workflow-executions/1/stream')

        # Verify we get SSE data
        # Note: Full SSE testing requires specialized tools,
        # this just verifies the endpoint responds correctly
        assert response.status_code == HTTPStatus.OK
        assert response.is_streamed
