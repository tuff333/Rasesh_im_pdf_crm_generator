# Download English language data for Tesseract
$tessdataDir = "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract\tessdata"
New-Item -ItemType Directory -Force -Path $tessdataDir

Write-Host "📥 Downloading English language data..."

# Download eng.traineddata from official repo
Invoke-WebRequest -Uri "https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata" -OutFile "$tessdataDir\eng.traineddata"

# Verify download
if (Test-Path "$tessdataDir\eng.traineddata") {
    Write-Host "✅ eng.traineddata downloaded successfully!"
    Write-Host "Location: $tessdataDir\eng.traineddata"
    Write-Host "File size: $((Get-Item "$tessdataDir\eng.traineddata").Length) bytes"
} else {
    Write-Host "❌ Download failed"
}