# Test portable Tesseract with proper error handling
import os
import sys
import pytesseract
from PIL import Image, ImageDraw, ImageFont

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set paths
tesseract_path = r"C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\tesseract.exe"
tessdata_path = r"C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\tessdata"

print("🔍 Testing Portable Tesseract Setup...")
print(f"Tesseract path: {tesseract_path}")
print(f"TESSDATA path: {tessdata_path}")
print(f"eng.traineddata exists: {os.path.exists(os.path.join(tessdata_path, 'eng.traineddata'))}")

# Verify files exist
if not os.path.exists(tesseract_path):
    print("❌ Tesseract executable not found!")
    sys.exit(1)

if not os.path.exists(os.path.join(tessdata_path, 'eng.traineddata')):
    print("❌ eng.traineddata not found!")
    sys.exit(1)

# Configure pytesseract
pytesseract.pytesseract.tesseract_cmd = tesseract_path
os.environ['TESSDATA_PREFIX'] = os.path.dirname(tesseract_path)

print("\n📋 Testing basic Tesseract functionality...")

try:
    # Test 1: Check Tesseract version
    version = pytesseract.get_tesseract_version()
    print(f"✅ Tesseract version: {version}")
    
    # Test 2: Create simple test image
    print("\n🖼️ Creating test image...")
    img = Image.new('RGB', (300, 100), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw text (using default font)
    draw.text((10, 30), "HELLO TESSERACT", fill='black', size=40)
    
    # Save test image
    test_image_path = "test_tesseract_image.png"
    img.save(test_image_path)
    print(f"✅ Test image created: {test_image_path}")
    
    # Test 3: Perform OCR
    print("\n🔤 Performing OCR...")
    text = pytesseract.image_to_string(img, lang='eng')
    print(f"OCR Result: '{text.strip()}'")
    
    # Test 4: Check confidence
    data = pytesseract.image_to_data(img, lang='eng', output_type=pytesseract.Output.DICT)
    confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
    print(f"✅ Average confidence: {avg_confidence:.1f}%")
    
    # Cleanup
    if os.path.exists(test_image_path):
        os.remove(test_image_path)
    
    print("\n🎉 Portable Tesseract is working perfectly!")
    
except Exception as e:
    print(f"\n❌ Tesseract error: {e}")
    print("Error details:")
    import traceback
    traceback.print_exc()
    
    # Additional debugging
    print("\n🔍 Debugging info:")
    print(f"Current directory: {os.getcwd()}")
    print(f"TESSDATA_PREFIX: {os.environ.get('TESSDATA_PREFIX', 'Not set')}")
    print(f"PATH: {os.environ.get('PATH', 'Not set')}")