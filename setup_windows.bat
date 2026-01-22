@echo off
setlocal

echo ============================================
echo Rasesh PDF CRM Generator - Windows Setup
echo =============================================

REM Check if we're in the right folder
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found!
    echo Please run this script from the project root folder:
    echo C:\projects\Rasesh_im_pdf_crm_generator
    pause
    exit /b
)

REM Check Python
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python/pip not found. Please install Python 3.10+ and add to PATH.
    pause
    exit /b
)

REM Install Python packages
echo Installing Python packages...
pip install --no-cache-dir -r requirements.txt

REM Create instance folder if missing
if not exist "instance" mkdir instance

REM Check if database needs reset
if exist "instance\suite.db" (
    echo.
    echo WARNING: Old database found with outdated schema!
    echo This will delete all existing data and recreate the database.
    echo.
    set /p resetDb="Reset database? (y/n): "
    if /i "%resetDb%"=="y" (
        echo Deleting old database...
        del /f instance\suite.db
        echo Database deleted.
    ) else (
        echo Please backup your data and then run this script again.
        pause
        exit /b
    )
)

REM --- GTK3 DETECTION (Multiple Methods) ---
set GTK_FOUND=0
set GTK_PATH=

REM Method 1: Check PATH via 'where'
where gdk-pixbuf-query-loaders >nul 2>&1
if %errorlevel% equ 0 (
    set GTK_FOUND=1
    for /f "delims=" %%i in ('where gdk-pixbuf-query-loaders') do set GTK_PATH=%%i
)

REM Method 2: Check common installation paths
if %GTK_FOUND% equ 0 (
    if exist "C:\Program Files\GTK3-Runtime Win64\bin\gdk-pixbuf-query-loaders.exe" (
        set GTK_FOUND=1
        set GTK_PATH=C:\Program Files\GTK3-Runtime Win64\bin\gdk-pixbuf-query-loaders.exe
    )
)

if %GTK_FOUND% equ 0 (
    if exist "C:\Program Files (x86)\GTK3-Runtime\bin\gdk-pixbuf-query-loaders.exe" (
        set GTK_FOUND=1
        set GTK_PATH=C:\Program Files (x86)\GTK3-Runtime\bin\gdk-pixbuf-query-loaders.exe
    )
)

if %GTK_FOUND% equ 0 (
    echo.
    echo ============================================
    echo ERROR: GTK3 Runtime NOT detected!
    echo ============================================
    echo.
    echo Please install GTK3 Runtime from:
    echo https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases/download/2022-01-04/gtk3-runtime-3.24.31-2022-01-04-ts-win64.exe
    echo.
    echo DURING INSTALLATION, CHECK:
    echo ☑ Add GTK3 runtime to the PATH environment variable
    echo.
    echo AFTER INSTALLING:
    echo 1. Close all PowerShell/CMD windows
    echo 2. Restart your PC
    echo 3. Run this setup script again
    echo ============================================
    pause
    exit /b
)

echo ✅ GTK3 Runtime detected: %GTK_PATH%

REM Create database (will be created on first run)
echo.
echo Setup complete!
echo.
echo To start the application:
echo 1. Run: python app.py
echo 2. Open browser: http://localhost:5000
echo.
echo The database will be automatically created on first run.
pause
endlocal