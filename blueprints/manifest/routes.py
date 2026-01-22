# C:\projects\Rasesh_im_pdf_crm_generator\blueprints\manifest\routes.py
from flask import render_template
from blueprints.manifest import manifest_bp

@manifest_bp.route('/')
def dashboard():
    return render_template('manifest/dashboard.html')