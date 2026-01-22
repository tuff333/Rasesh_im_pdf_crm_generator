# C:\projects\Rasesh_im_pdf_crm_generator\config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "instance", "suite.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Portable upload paths (relative to project root)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    LOGO_FOLDER = os.path.join(UPLOAD_FOLDER, 'logos')
    SIGNATURE_FOLDER = os.path.join(UPLOAD_FOLDER, 'signatures')
    INVOICE_FOLDER = os.path.join(UPLOAD_FOLDER, 'invoices')
    REDACTED_FOLDER = os.path.join(UPLOAD_FOLDER, 'redacted_pdfs')
    MANIFEST_FOLDER = os.path.join(UPLOAD_FOLDER, 'manifests')
    
    # PDF settings
    PDF_WIDTH = 210  # mm (A4)
    PDF_HEIGHT = 297  # mm
    DEFAULT_TEMPLATE = 'classic'
    
    # Security
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size