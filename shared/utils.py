# C:\projects\Rasesh_im_pdf_crm_generator\shared\utils.py
import os
import re
from jinja2 import Template
from datetime import datetime
import base64
from shared.models import Invoice  # FIX: Import Invoice model

def generate_invoice_pdf(invoice, output_folder, company_settings):
    """Generate PDF with proper logo & signature handling + custom naming"""
    
    try:
        from weasyprint import HTML, CSS
        weasyprint_available = True
    except ImportError as e:
        print(f"WARNING: WeasyPrint failed: {e}")
        return None
    
    # Calculate totals
    subtotal = sum(item.quantity * item.price for item in invoice.line_items)
    tax_amount = subtotal * invoice.tax_rate
    total = subtotal + tax_amount + invoice.shipping_cost
    
    # Prepare logo for embedding (fix path issues)
    logo_data = None
    if company_settings and company_settings.default_logo_path:
        logo_path = company_settings.default_logo_path
        if os.path.exists(logo_path):
            # Detect image type
            ext = os.path.splitext(logo_path)[1].lower()
            mime_type = 'image/png' if ext == '.png' else 'image/jpeg'
            with open(logo_path, 'rb') as f:
                logo_data = f"data:{mime_type};base64,{base64.b64encode(f.read()).decode()}"
    
    # Prepare signature for embedding
    signature_data = None
    if invoice.signature and invoice.signature.image_path:
        sig_path = invoice.signature.image_path
        if os.path.exists(sig_path):
            # Detect image type
            ext = os.path.splitext(sig_path)[1].lower()
            mime_type = 'image/png' if ext == '.png' else 'image/jpeg'
            with open(sig_path, 'rb') as f:
                signature_data = f"data:{mime_type};base64,{base64.b64encode(f.read()).decode()}"
    
    # Get template
    template_path = os.path.join('templates', 'invoice', f'invoice_{invoice.template}.html')
    if not os.path.exists(template_path):
        print(f"ERROR: Template not found: {template_path}")
        return None
        
    with open(template_path, 'r') as f:
        template = Template(f.read())
    
    # Prepare ship_from data
    ship_from_company = invoice.vendor.company_name if invoice.vendor else 'Medicine Wheel Ranch Inc.'
    ship_from_name = invoice.vendor.name if invoice.vendor else 'Tyler LeBlanc'
    ship_from_address = invoice.vendor.address if invoice.vendor else '443 North Russell Road\nRussell, ON, Canada K4R 1E5'
    ship_from_phone = invoice.vendor.phone if invoice.vendor else '(613) 266-4806'
    ship_from_email = invoice.vendor.email if invoice.vendor else 'tyler@tylerleblanc.com'
    
    # Render HTML
    html_content = template.render(
        invoice=invoice,
        company=company_settings,
        ship_from_company=ship_from_company,
        ship_from_name=ship_from_name,
        ship_from_address=ship_from_address,
        ship_from_phone=ship_from_phone,
        ship_from_email=ship_from_email,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total=total,
        logo_data=logo_data,
        signature_data=signature_data,
        date_generated=datetime.now()
    )
    
    # Generate filename: 2026-01-19 - MWR-104 - Sample PO - Gripon420_Rasesh.pdf
    # Format: DATE - INV_NUMBER - TYPE - COMPANY_PERSON.pdf
    date_str = invoice.invoice_date.strftime('%Y-%m-%d')
    inv_num = invoice.invoice_number  # e.g., MWR-104
    inv_type = invoice.invoice_type   # e.g., Sample PO
    company_name = re.sub(r'[^a-zA-Z0-9]', '', invoice.ship_to_company or 'Unknown')[:20]
    person_name = re.sub(r'[^a-zA-Z0-9]', '', invoice.ship_to_name or 'Unknown')[:20]
    
    filename = f"{date_str} - {inv_num} - {inv_type} - {company_name}_{person_name}.pdf"
    pdf_path = os.path.join(output_folder, filename)
    
    # Ensure output folder exists
    os.makedirs(output_folder, exist_ok=True)
    
    # Generate PDF with better CSS support
    HTML(string=html_content).write_pdf(pdf_path, stylesheets=[
        CSS(string='@page { size: A4; margin: 20mm; }')
    ])
    
    return pdf_path

def get_next_invoice_number(prefix='MWR'):
    """Get next sequential invoice number"""
    last_inv = Invoice.query.filter(
        Invoice.invoice_number.op('regexp')(rf'^{prefix}-\d+$')
    ).order_by(Invoice.id.desc()).first()
    
    if last_inv:
        # Extract number after prefix
        match = re.search(rf'{prefix}-(\d+)', last_inv.invoice_number)
        if match:
            next_num = int(match.group(1)) + 1
        else:
            next_num = 1
    else:
        next_num = 1
    
    return f"{prefix}-{next_num:03d}"

def validate_invoice_number(number):
    """Validate invoice number format"""
    pattern = r'^[A-Z]{2,5}-\d{3,6}$'
    return re.match(pattern, number) is not None