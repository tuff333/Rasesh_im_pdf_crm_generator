# C:\projects\Rasesh_im_pdf_crm_generator\app.py
import os
from flask import Flask
from shared.database import init_db, db
from blueprints.invoice import invoice_bp
from blueprints.redactor import redactor_bp
from blueprints.manifest import manifest_bp
from blueprints.contacts import contacts_bp
from config import Config  # Import the Config class

# Force relative paths for portability
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def create_app():
    app = Flask(__name__)
    
    # Load configuration from Config class
    app.config.from_object(Config)
    
    # Override with portable paths
    app.config['BASE_DIR'] = BASE_DIR
    app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads')
    app.config['LOGO_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads', 'logos')
    app.config['SIGNATURE_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads', 'signatures')
    app.config['INVOICE_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads', 'invoices')
    app.config['REDACTED_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads', 'redacted_pdfs')
    app.config['MANIFEST_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads', 'manifests')
    
    # Create all upload folders if missing
    for folder in [app.config['LOGO_FOLDER'], app.config['SIGNATURE_FOLDER'], 
                   app.config['INVOICE_FOLDER'], app.config['REDACTED_FOLDER'], 
                   app.config['MANIFEST_FOLDER']]:
        os.makedirs(folder, exist_ok=True)
    
    # Initialize shared DB
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(invoice_bp, url_prefix='/invoice')
    app.register_blueprint(redactor_bp, url_prefix='/redactor')
    app.register_blueprint(manifest_bp, url_prefix='/manifest')
    app.register_blueprint(contacts_bp, url_prefix='/contacts')
    
    @app.route('/')
    def dashboard():
        return render_template('dashboard.html')
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)