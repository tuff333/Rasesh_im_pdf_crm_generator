from flask import Blueprint

redactor_bp = Blueprint('redactor', __name__, template_folder='templates')

from . import routes