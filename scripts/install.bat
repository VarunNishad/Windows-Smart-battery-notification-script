@echo off
setlocal enabledelayedexpansion

echo =====================================================
echo   Battery Notification System - One-Click Installer
echo =====================================================
echo.

:: Set installation directories
set "TARGET_DIR=%USERPROFILE%\Documents\python Projects\Battery Notification"
set "TARGET_SRC=%TARGET_DIR%\src"
set "TARGET_SOUNDS=%TARGET_DIR%\sounds"
set "TARGET_SCRIPTS=%TARGET_DIR%\scripts"

:: Source directories (relative to this script location)
set "BASE_DIR=%~dp0..\"

:: Create installation directories
echo [+] Creating installation structure at:
echo     %TARGET_DIR%
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"
if not exist "%TARGET_SRC%" mkdir "%TARGET_SRC%"
if not exist "%TARGET_SOUNDS%" mkdir "%TARGET_SOUNDS%"
if not exist "%TARGET_SCRIPTS%" mkdir "%TARGET_SCRIPTS%"

:: Check if Python is installed
echo.
echo [+] Checking Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [!] Python is not found.
    echo [+] Attempting to install via winget...
    winget --version >nul 2>&1
    if %errorLevel% equ 0 (
        winget install Python.Python.3.11 --silent --accept-package-agreements --accept-source-agreements
        echo [✓] Python installed. Please RESTART this installer.
    ) else (
        echo [!] Please install Python 3.7+ from https://python.org/downloads/
        echo [!] CRITICAL: Make sure to check "Add Python to PATH" during installation.
    )
    pause
    exit /b 1
) else (
    echo [✓] Python is ready.
)

:: Install required Python packages
echo.
echo [+] Installing dependencies from requirements.txt...
pip install -r "%BASE_DIR%requirements.txt"
if %errorLevel% neq 0 (
    echo [!] Warning: Some dependencies may have failed to install.
) else (
    echo [✓] Dependencies installed.
)

:: Copy files
echo.
echo [+] Deploying project files...

:: Copy Source
xcopy "%BASE_DIR%src\*" "%TARGET_SRC%\" /E /I /Y >nul
echo [✓] Core logic deployed

:: Copy Sounds
xcopy "%BASE_DIR%sounds\*" "%TARGET_SOUNDS%\" /E /I /Y >nul
echo [✓] Audio assets deployed

:: Copy Scripts
xcopy "%BASE_DIR%scripts\*" "%TARGET_SCRIPTS%\" /E /I /Y >nul
echo [✓] Control scripts deployed

:: Root files & Configuration
copy "%BASE_DIR%requirements.txt" "%TARGET_DIR%\" /Y >nul
if exist "%BASE_DIR%config.ini.example" copy "%BASE_DIR%config.ini.example" "%TARGET_DIR%\" /Y >nul

:: Create config.ini if it doesn't exist
if not exist "%TARGET_DIR%\config.ini" (
    if exist "%BASE_DIR%config.ini" (
        copy "%BASE_DIR%config.ini" "%TARGET_DIR%\config.ini" /Y >nul
    ) else (
        copy "%BASE_DIR%config.ini.example" "%TARGET_DIR%\config.ini" /Y >nul
    )
    echo [✓] Configuration initialized
)

echo.
echo [✓] INSTALLATION COMPLETE!
echo.

:startup_prompt
echo Would you like to enable automatic startup? [Y/N]: 
set /p choice=
if /i "%choice%"=="Y" (
    echo [+] Adding to Windows Startup folder...
    copy "%TARGET_SCRIPTS%\run_silent.vbs" "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\battery_notification.vbs" /Y >nul
    echo [✓] Auto-startup enabled.
) else if /i "%choice%"=="N" (
    echo [!] Auto-startup skipped.
) else (
    goto startup_prompt
)

echo.
echo =====================================================
echo   Summary
echo   Location: %TARGET_DIR%
echo   Startup : %choice%
echo =====================================================
echo.
echo To launch the script now, run:
echo "%TARGET_SCRIPTS%\run_silent.vbs"
echo.
pause