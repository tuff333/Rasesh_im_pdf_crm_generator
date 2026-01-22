# Extract portable Tesseract without installing
$tesseractExe = "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\tesseract-ocr-w64-setup-5.5.0.20241111_2.exe"
$extractDir = "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\extracted"

Write-Host "📦 Extracting Tesseract files..."

# Create extraction directory
New-Item -ItemType Directory -Force -Path $extractDir

# Extract using 7-Zip or Windows built-in
try {
    # Try built-in extraction first
    Write-Host "Extracting with Windows built-in..."
    Start-Process -FilePath $tesseractExe -ArgumentList "/S /D=$extractDir" -Wait -NoNewWindow
    
    # If that doesn't work, try 7-Zip
    if (!(Test-Path "$extractDir\tesseract.exe")) {
        Write-Host "Trying 7-Zip extraction..."
        & "C:\Program Files\7-Zip\7z.exe" x $tesseractExe -o"$extractDir" -y
    }
    
    # Copy essential files
    if (Test-Path "$extractDir\tesseract.exe") {
        Write-Host "✅ Tesseract extracted successfully!"
        
        # Copy to main tesseract folder
        Copy-Item "$extractDir\*" "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\" -Recurse -Force
        
        Write-Host "✅ Files copied to tools/tesseract/"
    } else {
        Write-Host "⚠️  Automatic extraction failed. Manual extraction needed."
    }
    
} catch {
    Write-Host "⚠️  Extraction error: $($_.Exception.Message)"
    Write-Host "Please extract manually using 7-Zip or WinRAR"
}