# C:\projects\Rasesh_im_pdf_crm_generator\blueprints\invoice\routes.py
from flask import (
    render_template, request, redirect, url_for, flash, 
    send_file, jsonify, current_app, send_from_directory
)
from blueprints.invoice import invoice_bp
from shared.models import db, Invoice, InvoiceItem, Vendor, HST_GST_Number, Signature, CompanySettings
from shared.utils import generate_invoice_pdf, validate_invoice_number
import os
from datetime import datetime
from werkzeug.utils import secure_filename

# INVOICE DASHBOARD
@invoice_bp.route('/')
def invoice_dashboard():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Invoice.query.order_by(Invoice.created_at.desc())
    if search:
        query = query.join(Vendor).filter(
            db.or_(
                Invoice.invoice_number.contains(search),
                Vendor.company_name.contains(search),
                Invoice.invoice_type.contains(search)
            )
        )
    
    invoices = query.paginate(page=page, per_page=20)
    monthly_count = Invoice.query.filter(db.extract('month', Invoice.invoice_date) == datetime.now().month).count()
    total_count = Invoice.query.count()
    
    return render_template(
        'invoice/dashboard.html', 
        invoices=invoices, 
        monthly_count=monthly_count, 
        total_count=total_count,
        search=search
    )

# CREATE INVOICE
@invoice_bp.route('/create', methods=['GET', 'POST'])
def create_invoice():
    if request.method == 'POST':
        try:
            # Create invoice instance
            invoice = Invoice()
            
            # FIX: Handle manual invoice number
            manual_number = request.form.get('manual_invoice_number', '').strip()
            if manual_number:
                # Validate format
                if not validate_invoice_number(manual_number):
                    flash('❌ Invalid format. Use: ABC-123 (e.g., MWR-104)', 'error')
                    return redirect(url_for('invoice.create_invoice'))
                
                # Check if exists
                if Invoice.query.filter_by(invoice_number=manual_number).first():
                    flash(f'❌ Invoice number {manual_number} already exists!', 'error')
                    return redirect(url_for('invoice.create_invoice'))
                
                invoice.invoice_number = manual_number
            else:
                # Auto-generate using static method
                invoice.invoice_number = Invoice.get_next_invoice_number(prefix='MWR')
            
            invoice.invoice_date = datetime.strptime(request.form['invoice_date'], '%Y-%m-%d').date()
            invoice.invoice_type = request.form.get('invoice_type', 'Order')
            invoice.po_number = request.form.get('po_number', '')
            
            # Vendor (ship from)
            invoice.vendor_id = request.form.get('vendor_id') or None
            
            # Ship To fields
            invoice.ship_to_name = request.form.get('ship_to_name', '')
            invoice.ship_to_company = request.form.get('ship_to_company', '')
            invoice.ship_to_address = request.form.get('ship_to_address', '')
            invoice.ship_to_phone = request.form.get('ship_to_phone', '')
            invoice.ship_to_email = request.form.get('ship_to_email', '')
            
            # Shipping details
            invoice.shipping_method = request.form.get('shipping_method', '')
            invoice.shipping_terms = request.form.get('shipping_terms', '')
            invoice.delivery_date = datetime.strptime(request.form['delivery_date'], '%Y-%m-%d').date() if request.form.get('delivery_date') else None
            
            # Tax & Payment
            invoice.hst_gst_number = request.form.get('hst_gst_number', '')
            invoice.tax_rate = float(request.form.get('tax_rate', 0.13))
            invoice.shipping_cost = float(request.form.get('shipping_cost', 0))
            
            # Comments & Terms
            invoice.comments = request.form.get('comments', '')
            invoice.terms_conditions = request.form.get('terms_conditions', '')
            
            # Template & Signature
            invoice.template = request.form.get('template', 'classic')
            invoice.signature_id = request.form.get('signature_id') or None
            
            db.session.add(invoice)
            db.session.flush()  # Get invoice.id
            
            # Add line items
            lot_numbers = request.form.getlist('lot_number[]')
            item_names = request.form.getlist('item_name[]')
            quantities = request.form.getlist('quantity[]')
            units = request.form.getlist('units[]')
            prices = request.form.getlist('price[]')
            
            for i in range(len(item_names)):
                if item_names[i].strip():  # Skip empty rows
                    item = InvoiceItem(
                        invoice_id=invoice.id,
                        lot_number=lot_numbers[i].strip() if i < len(lot_numbers) else '',
                        item_name=item_names[i].strip(),
                        quantity=float(quantities[i]) if i < len(quantities) and quantities[i] else 0,
                        units=units[i].strip() if i < len(units) else 'g',
                        price=float(prices[i]) if i < len(prices) and prices[i] else 0
                    )
                    db.session.add(item)
            
            db.session.commit()
            
            # FIX: Pass company_settings to PDF generation
            company = CompanySettings.query.first()
            pdf_path = generate_invoice_pdf(invoice, current_app.config['INVOICE_FOLDER'], company)
            invoice.pdf_path = pdf_path
            db.session.commit()
            
            flash(f'✅ Invoice {invoice.invoice_number} created successfully!', 'success')
            return redirect(url_for('invoice.preview_invoice', id=invoice.id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error creating invoice: {str(e)}', 'error')
            return redirect(url_for('invoice.create_invoice'))
    
    # GET: Show create form
    vendors = Vendor.query.filter_by(is_active=True).order_by(Vendor.company_name).all()
    gst_numbers = HST_GST_Number.query.order_by(HST_GST_Number.number).all()
    signatures = Signature.query.order_by(Signature.name).all()
    company = CompanySettings.query.first()
    
    return render_template(
        'invoice/create.html', 
        vendors=vendors, 
        gst_numbers=gst_numbers, 
        signatures=signatures, 
        company=company,
        today=datetime.today().strftime('%Y-%m-%d')
    )

# EDIT INVOICE
@invoice_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            # Update invoice fields
            invoice.invoice_date = datetime.strptime(request.form['invoice_date'], '%Y-%m-%d').date()
            invoice.invoice_type = request.form.get('invoice_type', 'Order')
            invoice.po_number = request.form.get('po_number', '')
            invoice.vendor_id = request.form.get('vendor_id') or None
            
            # Ship To fields
            invoice.ship_to_name = request.form.get('ship_to_name', '')
            invoice.ship_to_company = request.form.get('ship_to_company', '')
            invoice.ship_to_address = request.form.get('ship_to_address', '')
            invoice.ship_to_phone = request.form.get('ship_to_phone', '')
            invoice.ship_to_email = request.form.get('ship_to_email', '')
            
            # Shipping details
            invoice.shipping_method = request.form.get('shipping_method', '')
            invoice.shipping_terms = request.form.get('shipping_terms', '')
            invoice.delivery_date = datetime.strptime(request.form['delivery_date'], '%Y-%m-%d').date() if request.form.get('delivery_date') else None
            
            # Tax & Payment
            invoice.hst_gst_number = request.form.get('hst_gst_number', '')
            invoice.tax_rate = float(request.form.get('tax_rate', 0.13))
            invoice.shipping_cost = float(request.form.get('shipping_cost', 0))
            
            # Comments & Terms
            invoice.comments = request.form.get('comments', '')
            invoice.terms_conditions = request.form.get('terms_conditions', '')
            
            # Template & Signature
            invoice.template = request.form.get('template', 'classic')
            invoice.signature_id = request.form.get('signature_id') or None
            
            # Delete old line items
            InvoiceItem.query.filter_by(invoice_id=invoice.id).delete()
            
            # Add updated line items
            lot_numbers = request.form.getlist('lot_number[]')
            item_names = request.form.getlist('item_name[]')
            quantities = request.form.getlist('quantity[]')
            units = request.form.getlist('units[]')
            prices = request.form.getlist('price[]')
            
            for i in range(len(item_names)):
                if item_names[i].strip():
                    item = InvoiceItem(
                        invoice_id=invoice.id,
                        lot_number=lot_numbers[i].strip() if i < len(lot_numbers) else '',
                        item_name=item_names[i].strip(),
                        quantity=float(quantities[i]) if i < len(quantities) and quantities[i] else 0,
                        units=units[i].strip() if i < len(units) else 'g',
                        price=float(prices[i]) if i < len(prices) and prices[i] else 0
                    )
                    db.session.add(item)
            
            # FIX: Pass company_settings to PDF regeneration
            company = CompanySettings.query.first()
            pdf_path = generate_invoice_pdf(invoice, current_app.config['INVOICE_FOLDER'], company)
            invoice.pdf_path = pdf_path
            
            db.session.commit()
            flash(f'✅ Invoice {invoice.invoice_number} updated successfully!', 'success')
            return redirect(url_for('invoice.preview_invoice', id=id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error updating invoice: {str(e)}', 'error')
            return redirect(url_for('invoice.edit_invoice', id=id))
    
    # GET: Show edit form
    vendors = Vendor.query.filter_by(is_active=True).order_by(Vendor.company_name).all()
    gst_numbers = HST_GST_Number.query.order_by(HST_GST_Number.number).all()
    signatures = Signature.query.order_by(Signature.name).all()
    company = CompanySettings.query.first()
    
    return render_template(
        'invoice/edit.html', 
        invoice=invoice,
        vendors=vendors, 
        gst_numbers=gst_numbers, 
        signatures=signatures, 
        company=company
    )

# DELETE INVOICE
@invoice_bp.route('/delete/<int:id>', methods=['POST'])
def delete_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    try:
        # Delete PDF file if exists
        if invoice.pdf_path and os.path.exists(invoice.pdf_path):
            os.remove(invoice.pdf_path)
        
        db.session.delete(invoice)
        db.session.commit()
        flash(f'✅ Invoice {invoice.invoice_number} deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error deleting invoice: {str(e)}', 'error')
    
    return redirect(url_for('invoice.invoice_dashboard'))

# PREVIEW INVOICE
@invoice_bp.route('/preview/<int:id>')
def preview_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    company = CompanySettings.query.first()  # FIX: Load company
    
    # Calculate totals
    subtotal = sum(item.quantity * item.price for item in invoice.line_items)
    tax_amount = subtotal * invoice.tax_rate
    total = subtotal + tax_amount + invoice.shipping_cost
    
    return render_template(
        f'invoice/preview_{invoice.template}.html',
        invoice=invoice,
        company=company,  # FIX: Pass company to template
        subtotal=subtotal,
        tax_amount=tax_amount,
        total=total
    )

# DOWNLOAD PDF
@invoice_bp.route('/download/<int:id>')
def download_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    if invoice.pdf_path and os.path.exists(invoice.pdf_path):
        return send_file(invoice.pdf_path, as_attachment=True, download_name=os.path.basename(invoice.pdf_path))
    else:
        flash('❌ PDF file not found. Please regenerate.', 'error')
        return redirect(url_for('invoice.invoice_dashboard'))

# REGENERATE PDF
@invoice_bp.route('/regenerate-pdf/<int:id>')
def regenerate_pdf(id):
    invoice = Invoice.query.get_or_404(id)
    try:
        company = CompanySettings.query.first()  # FIX: Load company
        pdf_path = generate_invoice_pdf(invoice, current_app.config['INVOICE_FOLDER'], company)
        invoice.pdf_path = pdf_path
        db.session.commit()
        flash(f'✅ PDF regenerated for {invoice.invoice_number}!', 'success')
    except Exception as e:
        flash(f'❌ Error regenerating PDF: {str(e)}', 'error')
    
    return redirect(url_for('invoice.preview_invoice', id=id))

# EXPORT TO EXCEL
@invoice_bp.route('/export-excel')
def export_excel():
    import pandas as pd
    from io import BytesIO
    
    invoices = Invoice.query.all()
    data = []
    for inv in invoices:
        subtotal = sum(item.quantity * item.price for item in inv.line_items)
        tax = subtotal * inv.tax_rate
        total = subtotal + tax + inv.shipping_cost
        data.append({
            'Invoice #': inv.invoice_number,
            'Date': inv.invoice_date,
            'Type': inv.invoice_type,
            'Vendor': inv.vendor.company_name if inv.vendor else 'N/A',
            'Ship To': inv.ship_to_company or inv.ship_to_name or 'N/A',
            'Subtotal': subtotal,
            'Tax': tax,
            'Shipping': inv.shipping_cost,
            'Total': total,
            'Status': 'Active'
        })
    
    df = pd.DataFrame(data)
    output = BytesIO()
    df.to_excel(output, index=False, sheet_name='Invoices')
    output.seek(0)
    
    return send_file(
        output,
        as_attachment=True,
        download_name=f'invoice_export_{datetime.now().strftime("%Y%m%d")}.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

# VENDOR MANAGEMENT
@invoice_bp.route('/vendors')
def manage_vendors():
    vendors = Vendor.query.order_by(Vendor.company_name).all()
    return render_template('invoice/vendors.html', vendors=vendors)

@invoice_bp.route('/vendors/add', methods=['POST'])
def add_vendor():
    try:
        vendor = Vendor(
            name=request.form['name'],
            company_name=request.form['company_name'],
            address=request.form['address'],
            phone=request.form['phone'],
            email=request.form['email'],
            hst_gst_number=request.form.get('hst_gst_number', '')
        )
        db.session.add(vendor)
        db.session.commit()
        flash('✅ Vendor added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error adding vendor: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_vendors'))

@invoice_bp.route('/vendors/edit/<int:id>', methods=['POST'])
def edit_vendor(id):
    vendor = Vendor.query.get_or_404(id)
    try:
        vendor.name = request.form['name']
        vendor.company_name = request.form['company_name']
        vendor.address = request.form['address']
        vendor.phone = request.form['phone']
        vendor.email = request.form['email']
        vendor.hst_gst_number = request.form.get('hst_gst_number', '')
        db.session.commit()
        flash('✅ Vendor updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error updating vendor: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_vendors'))

@invoice_bp.route('/vendors/delete/<int:id>', methods=['POST'])
def delete_vendor(id):
    vendor = Vendor.query.get_or_404(id)
    try:
        # Check if vendor is used in any invoices
        if Invoice.query.filter_by(vendor_id=vendor.id).first():
            flash('❌ Cannot delete vendor. It is used in invoices.', 'error')
        else:
            db.session.delete(vendor)
            db.session.commit()
            flash('✅ Vendor deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error deleting vendor: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_vendors'))

# SIGNATURE MANAGEMENT
@invoice_bp.route('/signatures')
def manage_signatures():
    signatures = Signature.query.order_by(Signature.name).all()
    return render_template('invoice/signatures.html', signatures=signatures)

@invoice_bp.route('/signatures/upload', methods=['POST'])
def upload_signature():
    try:
        if 'signature_image' not in request.files:
            flash('❌ No file selected.', 'error')
            return redirect(url_for('invoice.manage_signatures'))
        
        file = request.files['signature_image']
        if file.filename == '':
            flash('❌ No file selected.', 'error')
            return redirect(url_for('invoice.manage_signatures'))
        
        if file:
            filename = secure_filename(f"sig_{datetime.now().timestamp()}_{file.filename}")
            filepath = os.path.join(current_app.config['SIGNATURE_FOLDER'], filename)
            file.save(filepath)
            
            # Check if this is the default signature
            is_default = 'is_default' in request.form
            
            # If setting as default, unset others
            if is_default:
                Signature.query.update({Signature.is_default: False})
            
            signature = Signature(
                name=request.form['name'],
                position=request.form['position'],
                image_path=filepath,
                is_default=is_default
            )
            db.session.add(signature)
            db.session.commit()
            flash('✅ Signature uploaded successfully!', 'success')
            
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error uploading signature: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_signatures'))

@invoice_bp.route('/signatures/set-default/<int:id>', methods=['POST'])
def set_default_signature(id):
    try:
        Signature.query.update({Signature.is_default: False})
        signature = Signature.query.get_or_404(id)
        signature.is_default = True
        db.session.commit()
        flash('✅ Default signature set!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_signatures'))

@invoice_bp.route('/signatures/delete/<int:id>', methods=['POST'])
def delete_signature(id):
    signature = Signature.query.get_or_404(id)
    try:
        # Delete image file
        if os.path.exists(signature.image_path):
            os.remove(signature.image_path)
        
        db.session.delete(signature)
        db.session.commit()
        flash('✅ Signature deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error deleting signature: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_signatures'))

# GST/HST MANAGEMENT
@invoice_bp.route('/gst-hst')
def manage_gst_hst():
    numbers = HST_GST_Number.query.order_by(HST_GST_Number.number).all()
    return render_template('invoice/gst_hst.html', numbers=numbers)

@invoice_bp.route('/gst-hst/add', methods=['POST'])
def add_gst_hst():
    try:
        is_default = 'is_default' in request.form
        if is_default:
            HST_GST_Number.query.update({HST_GST_Number.is_default: False})
        
        number = HST_GST_Number(
            number=request.form['number'],
            description=request.form.get('description', ''),
            is_default=is_default
        )
        db.session.add(number)
        db.session.commit()
        flash('✅ HST/GST number added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error adding HST/GST number: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_gst_hst'))

@invoice_bp.route('/gst-hst/edit/<int:id>', methods=['POST'])
def edit_gst_hst(id):
    number = HST_GST_Number.query.get_or_404(id)
    try:
        is_default = 'is_default' in request.form
        if is_default:
            HST_GST_Number.query.update({HST_GST_Number.is_default: False})
        
        number.number = request.form['number']
        number.description = request.form.get('description', '')
        number.is_default = is_default
        db.session.commit()
        flash('✅ HST/GST number updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error updating HST/GST number: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_gst_hst'))

@invoice_bp.route('/gst-hst/delete/<int:id>', methods=['POST'])
def delete_gst_hst(id):
    number = HST_GST_Number.query.get_or_404(id)
    try:
        if number.is_default:
            flash('❌ Cannot delete the default HST/GST number.', 'error')
        else:
            db.session.delete(number)
            db.session.commit()
            flash('✅ HST/GST number deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error deleting HST/GST number: {str(e)}', 'error')
    
    return redirect(url_for('invoice.manage_gst_hst'))

# COMPANY SETTINGS
@invoice_bp.route('/company-settings', methods=['GET', 'POST'])
def company_settings():
    company = CompanySettings.query.first()
    if not company:
        company = CompanySettings()
        db.session.add(company)
        db.session.commit()
    
    if request.method == 'POST':
        try:
            company.company_name = request.form['company_name']
            company.address = request.form['address']
            company.phone = request.form['phone']
            company.email = request.form['email']
            company.hst_gst_number = request.form.get('hst_gst_number', '')
            company.default_shipping_method = request.form.get('default_shipping_method', '')
            company.default_shipping_terms = request.form.get('default_shipping_terms', '')
            
            # Handle logo upload
            if 'logo' in request.files:
                file = request.files['logo']
                if file.filename != '':
                    filename = secure_filename(f"logo_{datetime.now().timestamp()}_{file.filename}")
                    filepath = os.path.join(current_app.config['LOGO_FOLDER'], filename)
                    file.save(filepath)
                    company.default_logo_path = filepath
            
            db.session.commit()
            flash('✅ Company settings saved successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error saving settings: {str(e)}', 'error')
        
        return redirect(url_for('invoice.company_settings'))
    
    return render_template('invoice/company_settings.html', company=company)

# AJAX: Get Vendor Details
@invoice_bp.route('/ajax/vendor/<int:id>')
def get_vendor(id):
    vendor = Vendor.query.get_or_404(id)
    return jsonify({
        'company_name': vendor.company_name,
        'address': vendor.address,
        'phone': vendor.phone,
        'email': vendor.email,
        'hst_gst_number': vendor.hst_gst_number
    })

# AJAX: Get GST/HST Details
@invoice_bp.route('/ajax/gst-hst/<int:id>')
def get_gst_hst(id):
    gst = HST_GST_Number.query.get_or_404(id)
    return jsonify({'number': gst.number, 'description': gst.description})