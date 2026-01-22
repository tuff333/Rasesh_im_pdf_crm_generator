from flask import Blueprint
manifest_bp = Blueprint('manifest', __name__, template_folder='templates')
from . import routes