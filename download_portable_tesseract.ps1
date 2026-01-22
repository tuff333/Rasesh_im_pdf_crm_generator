# Download portable Tesseract with all DLLs
$tesseractDir = "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract"
New-Item -ItemType Directory -Force -Path $tesseractDir

Write-Host "📦 Downloading portable Tesseract..."

# Download from UB Mannheim (portable version)
try {
    # Main portable package
    $portableUrl = "https://github.com/UB-Mannheim/tesseract/wiki"
    Write-Host "Please download manually from: $portableUrl"
    Write-Host "Look for 'tesseract-portable.zip' or similar"
    
    # Alternative: Download specific portable build
    $directUrl = "https://github.com/UB-Mannheim/tesseract/releases/download/v5.3.0.20221214/tesseract-ocr-w64-setup-v5.3.0.20221214.exe"
    Write-Host "Trying direct download..."
    
    # Download as ZIP first
    $tempZip = "$tesseractDir\tesseract_temp.exe"
    Invoke-WebRequest -Uri $directUrl -OutFile $tempZip -UseBasicParsing
    
    Write-Host "✅ Downloaded! Now extracting..."
    Write-Host "Please extract manually using 7-Zip or WinRAR to: $tesseractDir"
    Write-Host "Then copy tesseract.exe and all DLL files to: $tesseractDir"
    
} catch {
    Write-Host "❌ Download failed: $($_.Exception.Message)"
    Write-Host "Please download manually from:"
    Write-Host "https://github.com/UB-Mannheim/tesseract/wiki"
    Write-Host "Look for portable/portable builds"
}