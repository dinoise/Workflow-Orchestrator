# ===================================
# Module and Service Imports
# ===================================
from flask import Blueprint, render_template, redirect, url_for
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
    """Redirect to executions list"""
    return redirect(url_for('web.executions'))

@bp.route('/executions')
def executions():
    """Workflow executions list page"""
    return render_template('executions.html')

@bp.route('/executions/<int:execution_id>')
def execution_detail(execution_id: int):
    """Workflow execution detail page"""
    return render_template('execution_detail.html', execution_id=execution_id)
