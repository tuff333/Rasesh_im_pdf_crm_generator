# C:\projects\Rasesh_im_pdf_crm_generator\reset_db.py
from shared.database import db
from app import create_app
import os

app = create_app()

with app.app_context():
    # Drop all tables
    db.drop_all()
    print("✅ Dropped all existing tables")
    
    # Create all tables with new schema
    db.create_all()
    print("✅ Created new database schema")
    
    # Add default company settings
    from shared.models import CompanySettings
    company = CompanySettings(
        company_name='Medicine Wheel Ranch Inc.',
        address='443 North Russell Road\nRussell, ON, Canada K4R 1E5',
        phone='(613) 266-4806',
        email='tyler@tylerleblanc.com'
    )
    db.session.add(company)
    db.session.commit()
    print("✅ Added default company settings")

print("\nDatabase reset complete! You can now run: python app.py")