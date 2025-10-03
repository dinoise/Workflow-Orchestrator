# ===================================
# Module and Service Imports
# ===================================
from http import HTTPStatus
from flask import Blueprint, render_template
from flask.wrappers import Response
from werkzeug import Response

# ==============================
# Blueprint Configuration
# ==============================
bp = Blueprint('workflows', __name__)

# ==============================
# Application Routes
# ==============================
from controllers import WorkflowController

# ==============================
# Application Routes
# ==============================

@bp.route('/api/workflow-executions', methods=['GET'])
def get_executions() -> tuple[Response, HTTPStatus]:
    """Get paginated workflow executions"""
    return WorkflowController.get_executions()

@bp.route('/api/workflow-executions/<int:execution_id>', methods=['GET'])
def get_execution_detail(execution_id: int) -> tuple[Response, HTTPStatus]:
    """Get execution detail with steps and logs"""
    return WorkflowController.get_execution_detail(execution_id)

@bp.route('/api/workflow-executions/<int:execution_id>/stream', methods=['GET'])
def stream_execution(execution_id: int) -> Response:
    """Stream execution updates via Server-Sent Events"""
    return WorkflowController.stream_execution(execution_id)

@bp.route('/api/trigger-workflow', methods=['POST'])
def init_flow() -> tuple[Response, HTTPStatus]:
    """ """
    return WorkflowController.init_flow()
