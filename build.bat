@echo off
echo ============================================
echo  Daily Cash Report - Build Executable
echo ============================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

REM Install dependencies
echo [1/3] Installing dependencies...
python -m pip install --user -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo [2/3] Building executable...
echo This may take a few minutes...
echo.

REM Build with PyInstaller
pyinstaller --noconfirm ^
    --onedir ^
    --windowed ^
    --name "DailyCashReport" ^
    --hidden-import customtkinter ^
    --hidden-import reportlab ^
    --hidden-import PIL ^
    --hidden-import tkcalendar ^
    --hidden-import babel.numbers ^
    --collect-all customtkinter ^
    --collect-all reportlab ^
    --collect-all tkcalendar ^
    main.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Build failed.
    pause
    exit /b 1
)

echo.
echo [3/3] Cleaning up...

REM Create data folders in dist
mkdir "dist\DailyCashReport\data" 2>nul
mkdir "dist\DailyCashReport\backups" 2>nul
mkdir "dist\DailyCashReport\exports" 2>nul
mkdir "dist\DailyCashReport\assets\icons" 2>nul

echo.
echo ============================================
echo  BUILD SUCCESSFUL!
echo ============================================
echo.
echo The executable is located at:
echo   dist\DailyCashReport\DailyCashReport.exe
echo.
echo You can distribute the entire "dist\DailyCashReport" folder.
echo.
pause
