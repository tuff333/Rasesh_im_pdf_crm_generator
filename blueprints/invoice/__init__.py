from flask import Blueprint

invoice_bp = Blueprint('invoice', __name__, template_folder='templates')

from . import routes