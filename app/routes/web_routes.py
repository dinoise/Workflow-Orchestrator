# ===================================
# Module and Service Imports
# ===================================
from flask import Blueprint, render_template
from werkzeug import Response

# ==============================
# Blueprint Configuration
# ==============================
bp = Blueprint('web', __name__)

# ==============================
# Application Routes
# ==============================

@bp.route('/')
def menu():
    """Redirige a la URL con ID de sesión"""

    return render_template('index.html')

@bp.route('/executions')
def executions():
    """Workflow executions list page"""
    return render_template('executions.html')

@bp.route('/executions/<int:execution_id>')
def execution_detail(execution_id: int):
    """Workflow execution detail page"""
    return render_template('execution_detail.html', execution_id=execution_id)
