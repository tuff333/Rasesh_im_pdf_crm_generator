# Download working portable Tesseract files
$tesseractDir = "C:\projects\Rasesh_im_pdf_crm_generator\tools\tesseract"

Write-Host "📥 Downloading portable Tesseract files..."

# Download individual files (working portable build)
$files = @{
    "tesseract.exe" = "https://github.com/tesseract-ocr/tesseract/releases/download/5.3.0/tesseract.exe"
    "tesseract50.dll" = "https://github.com/tesseract-ocr/tesseract/releases/download/5.3.0/tesseract50.dll"
    "tesseract50d.dll" = "https://github.com/tesseract-ocr/tesseract/releases/download/5.3.0/tesseract50d.dll"
}

foreach ($file in $files.GetEnumerator()) {
    try {
        $url = $file.Value
        $output = "$tesseractDir\$($file.Key)"
        
        Write-Host "Downloading: $($file.Key)"
        Invoke-WebRequest -Uri $url -OutFile $output -UseBasicParsing
        
        if (Test-Path $output) {
            Write-Host "✅ Downloaded: $($file.Key)"
        }
    } catch {
        Write-Host "❌ Failed to download: $($file.Key)"
    }
}

# Download language data
Write-Host "📥 Downloading language data..."
$langUrl = "https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata"
$langOutput = "$tesseractDir\tessdata\eng.traineddata"

New-Item -ItemType Directory -Force -Path "$tesseractDir\tessdata"
Invoke-WebRequest -Uri $langUrl -OutFile $langOutput -UseBasicParsing

Write-Host "✅ All files downloaded!"