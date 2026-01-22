from flask import render_template, request, jsonify, send_file, current_app
from blueprints.redactor import redactor_bp
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime
import base64
import re
import io
from shared.models import db

# Configure portable Tesseract
BASE_DIR = current_app.config.get('BASE_DIR', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TESSERACT_PATH = os.path.join(BASE_DIR, 'tools', 'tesseract', 'tesseract.exe')
TESSDATA_PATH = os.path.join(BASE_DIR, 'tools', 'tesseract', 'tessdata')

# Import PDF processing
try:
    import fitz  # PyMuPDF
    from PIL import Image, ImageDraw
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️  PyMuPDF/PIL not available. PDF processing disabled.")

# Import Tesseract
try:
    import pytesseract
    if os.path.exists(TESSERACT_PATH) and os.path.exists(os.path.join(TESSDATA_PATH, 'eng.traineddata')):
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
        os.environ['TESSDATA_PREFIX'] = os.path.dirname(TESSERACT_PATH)
        TESSERACT_AVAILABLE = True
        print(f"✅ Portable Tesseract configured: {TESSERACT_PATH}")
    else:
        TESSERACT_AVAILABLE = False
        print("⚠️  Tesseract files not found at expected locations")
except ImportError:
    TESSERACT_AVAILABLE = False
    print("⚠️  pytesseract not installed")

@redactor_bp.route('/')
def dashboard():
    """Main redactor dashboard"""
    return render_template('redactor/dashboard.html', 
                           pdf_available=PDF_AVAILABLE,
                           tesseract_available=TESSERACT_AVAILABLE)

@redactor_bp.route('/upload', methods=['POST'])
def upload_pdf():
    """Upload PDF for redaction"""
    try:
        if 'pdf_file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['pdf_file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Generate unique filename
            filename = secure_filename(f"redact_{datetime.now().timestamp()}_{file.filename}")
            filepath = os.path.join(current_app.config['REDACTED_FOLDER'], filename)
            
            # Save uploaded file
            file.save(filepath)
            
            # Extract text and images for analysis
            pdf_data = extract_pdf_content(filepath)
            
            # Generate redaction suggestions
            suggestions = generate_redaction_suggestions(pdf_data)
            
            return jsonify({
                'success': True,
                'file_id': filename,
                'suggestions': suggestions,
                'text_preview': pdf_data['text'][:500] + '...' if len(pdf_data['text']) > 500 else pdf_data['text'],
                'page_count': pdf_data['page_count']
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@redactor_bp.route('/suggest', methods=['POST'])
def get_suggestions():
    """Get AI redaction suggestions for uploaded PDF"""
    try:
        data = request.get_json()
        file_id = data.get('file_id')
        
        if not file_id:
            return jsonify({'error': 'No file ID provided'}), 400
        
        filepath = os.path.join(current_app.config['REDACTED_FOLDER'], file_id)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        # Extract text and generate suggestions
        pdf_data = extract_pdf_content(filepath)
        suggestions = generate_redaction_suggestions(pdf_data)
        
        return jsonify({
            'success': True,
            'suggestions': suggestions,
            'text_preview': pdf_data['text'][:500] + '...' if len(pdf_data['text']) > 500 else pdf_data['text'],
            'page_count': pdf_data['page_count']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@redactor_bp.route('/redact', methods=['POST'])
def apply_redaction():
    """Apply selected redactions to PDF"""
    try:
        data = request.get_json()
        file_id = data.get('file_id')
        redactions = data.get('redactions', [])
        
        if not file_id or not redactions:
            return jsonify({'error': 'Missing file ID or redactions'}), 400
        
        # Load original PDF
        original_path = os.path.join(current_app.config['REDACTED_FOLDER'], file_id)
        if not os.path.exists(original_path):
            return jsonify({'error': 'Original file not found'}), 404
        
        # Generate redacted version
        redacted_filename = f"redacted_{datetime.now().timestamp()}_{file_id}"
        redacted_path = os.path.join(current_app.config['REDACTED_FOLDER'], redacted_filename)
        
        # Apply redactions
        success = apply_redactions_to_pdf(original_path, redacted_path, redactions)
        
        if success:
            return jsonify({
                'success': True,
                'file_id': redacted_filename,
                'download_url': f'/redactor/download/{redacted_filename}'
            })
        else:
            return jsonify({'error': 'Failed to apply redactions'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@redactor_bp.route('/download/<filename>')
def download_redacted(filename):
    """Download redacted PDF"""
    try:
        filepath = os.path.join(current_app.config['REDACTED_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, as_attachment=True, 
                        download_name=f"redacted_{filename.split('_', 2)[-1]}")
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@redactor_bp.route('/preview/<filename>')
def preview_pdf(filename):
    """Preview redacted PDF in browser"""
    try:
        filepath = os.path.join(current_app.config['REDACTED_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, as_attachment=False)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Helper Functions
def allowed_file(filename):
    """Check if file is allowed PDF"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['pdf']

def extract_pdf_content(filepath):
    """Extract text and images from PDF using PyMuPDF"""
    content = {
        'text': '',
        'images': [],
        'page_count': 0
    }
    
    try:
        doc = fitz.open(filepath)
        content['page_count'] = len(doc)
        
        for page_num, page in enumerate(doc):
            # Extract text
            content['text'] += page.get_text()
            
            # Extract images for OCR
            image_list = page.get_images()
            for img_index, img in enumerate(image_list):
                try:
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        img_data = pix.tobytes("png")
                        content['images'].append({
                            'page': page_num + 1,
                            'data': base64.b64encode(img_data).decode(),
                            'xref': xref
                        })
                    pix = None
                except:
                    continue
        
        doc.close()
        
    except Exception as e:
        print(f"Error extracting PDF content: {e}")
    
    return content

def perform_ocr_on_image(image_data):
    """Perform OCR on image using portable Tesseract"""
    if not TESSERACT_AVAILABLE:
        return ""
    
    try:
        # Decode base64 image
        img_bytes = base64.b64decode(image_data)
        img = Image.open(io.BytesIO(img_bytes))
        
        # Perform OCR
        text = pytesseract.image_to_string(img, lang='eng')
        return text.strip()
        
    except Exception as e:
        print(f"OCR error: {e}")
        return ""

def generate_redaction_suggestions(content):
    """Generate AI redaction suggestions from PDF content"""
    suggestions = []
    
    # Combine text from PDF and OCR
    full_text = content['text']
    
    # Perform OCR on extracted images
    for img in content['images']:
        ocr_text = perform_ocr_on_image(img['data'])
        if ocr_text:
            full_text += f"\n[Page {img['page']} OCR]: {ocr_text}"
    
    # PII Patterns (enhanced for cannabis industry)
    patterns = {
        'EMAIL': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'PHONE': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
        'SSN': r'\b\d{3}-\d{2}-\d{4}\b',
        'CREDIT_CARD': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        'CANADA_HC_LICENCE': r'\b[A-Z]{2}\d{8,10}\b',  # Health Canada licence
        'LOT_NUMBER': r'\b[A-Z]{2,5}\d{6,10}\b',  # Cannabis lot numbers
        'LICENSE_NUMBER': r'\b\d{8,12}\b',  # General licence patterns
    }
    
    for label, pattern in patterns.items():
        matches = re.finditer(pattern, full_text, re.IGNORECASE)
        for match in matches:
            # Avoid duplicates
            if not any(s['text'] == match.group() for s in suggestions):
                suggestions.append({
                    'text': match.group(),
                    'label': label,
                    'start': match.start(),
                    'end': match.end(),
                    'page': 1,  # Will enhance with page mapping later
                    'confidence': 0.85,
                    'source': 'regex'
                })
    
    return suggestions

def apply_redactions_to_pdf(input_path, output_path, redactions):
    """Apply redactions to PDF using PyMuPDF"""
    try:
        doc = fitz.open(input_path)
        
        for redaction in redactions:
            text = redaction.get('text', '')
            label = redaction.get('label', '')
            page_num = redaction.get('page', 1) - 1
            
            if page_num < len(doc):
                page = doc[page_num]
                
                # Find text and redact
                text_instances = page.search_for(text)
                for inst in text_instances:
                    # Add redaction annotation
                    page.add_redact_annot(inst, fill=(0, 0, 0))  # Black box
                
                # Apply redactions
                page.apply_redactions()
        
        # Save redacted PDF
        doc.save(output_path)
        doc.close()
        return True
        
    except Exception as e:
        print(f"Error applying redactions: {e}")
        return False