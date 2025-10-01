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
