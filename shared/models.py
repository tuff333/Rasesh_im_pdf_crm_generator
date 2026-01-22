# C:\projects\Rasesh_im_pdf_crm_generator\shared\models.py
from shared.database import db
from datetime import datetime
import re  # FIX: Required for invoice number regex

# INVOICE TABLES (from Invoice_software)
class Invoice(db.Model):
    __tablename__ = 'invoices'
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    invoice_date = db.Column(db.Date, nullable=False)
    invoice_type = db.Column(db.String(20), default='Order')  # Sample/Order
    po_number = db.Column(db.String(100))  # NEW: P.O. Number
    
    # Ship From (Vendor)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendors.id'))
    
    # Ship To (Customer)
    ship_to_name = db.Column(db.String(255))  # NEW
    ship_to_company = db.Column(db.String(255))  # NEW
    ship_to_address = db.Column(db.Text)  # NEW
    ship_to_phone = db.Column(db.String(50))  # NEW
    ship_to_email = db.Column(db.String(255))  # NEW
    
    # Shipping details
    shipping_method = db.Column(db.String(100))
    shipping_terms = db.Column(db.String(200))
    delivery_date = db.Column(db.Date)
    
    # Tax & Payment
    hst_gst_number = db.Column(db.String(50))
    tax_rate = db.Column(db.Float, default=0.13)
    shipping_cost = db.Column(db.Float, default=0.0)
    
    # Comments & Terms
    comments = db.Column(db.Text)
    terms_conditions = db.Column(db.Text)
    
    # Template & Signature
    template = db.Column(db.String(20), default='classic')
    signature_id = db.Column(db.Integer, db.ForeignKey('signatures.id'))
    
    # Line items
    line_items = db.relationship('InvoiceItem', backref='invoice', cascade='all, delete-orphan', lazy=True)
    
    # PDF path
    pdf_path = db.Column(db.String(255))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # FIX: Removed old generate_invoice_number() method
    
    @staticmethod
    def get_next_invoice_number(prefix='MWR', start_from=None):
        """Get next sequential invoice number with optional manual override"""
        if start_from:
            # Validate user-provided number
            if Invoice.query.filter_by(invoice_number=start_from).first():
                raise ValueError(f"Invoice number {start_from} already exists")
            return start_from
        
        # Auto-generate next number
        last_inv = Invoice.query.filter(
            Invoice.invoice_number.op('regexp')(rf'^{prefix}-\d+$')
        ).order_by(Invoice.id.desc()).first()
        
        if last_inv:
            # Extract numeric part
            match = re.search(rf'{prefix}-(\d+)', last_inv.invoice_number)
            if match:
                next_num = int(match.group(1)) + 1
            else:
                next_num = 1
        else:
            next_num = 1
        
        return f"{prefix}-{next_num:03d}"

class InvoiceItem(db.Model):
    __tablename__ = 'invoice_items'
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'), nullable=False)
    lot_number = db.Column(db.String(100))
    item_name = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    units = db.Column(db.String(50), default='g')
    price = db.Column(db.Float, nullable=False)
    # REMOVED: net_weight_g (redundant - use quantity + units)

class Vendor(db.Model):
    __tablename__ = 'vendors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    company_name = db.Column(db.String(255))
    address = db.Column(db.Text)
    phone = db.Column(db.String(50))
    email = db.Column(db.String(255))
    hst_gst_number = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class HST_GST_Number(db.Model):
    __tablename__ = 'hst_gst_numbers'
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_default = db.Column(db.Boolean, default=False)

class Signature(db.Model):
    __tablename__ = 'signatures'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    position = db.Column(db.String(255))
    image_path = db.Column(db.String(255), nullable=False)
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CompanySettings(db.Model):
    __tablename__ = 'company_settings'
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(255), default='Your Company')
    address = db.Column(db.Text)
    phone = db.Column(db.String(50))
    email = db.Column(db.String(255))
    default_logo_path = db.Column(db.String(255))
    default_shipping_method = db.Column(db.String(100))
    default_shipping_terms = db.Column(db.Text)
    hst_gst_number = db.Column(db.String(50))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)