# C:\projects\Rasesh_im_pdf_crm_generator\test_config.py
import os  # FIX: Add this import
from app import create_app

app = create_app()

with app.app_context():
    print("✅ Config loaded successfully:")
    print(f"  SIGNATURE_FOLDER: {app.config['SIGNATURE_FOLDER']}")
    print(f"  INVOICE_FOLDER: {app.config['INVOICE_FOLDER']}")
    print(f"  UPLOAD_FOLDER: {app.config['UPLOAD_FOLDER']}")
    print(f"  All folders exist: {os.path.isdir(app.config['SIGNATURE_FOLDER'])}")