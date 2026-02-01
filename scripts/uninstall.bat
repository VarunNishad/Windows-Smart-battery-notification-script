@echo off
setlocal

echo =====================================================
echo   Battery Notification System Uninstaller
echo =====================================================
echo.

set "TARGET_DIR=%USERPROFILE%\Documents\python Projects\Battery Notification"
set "STARTUP_VBS=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\battery_notification.vbs"

echo 1. Removing from Windows Startup...
if exist "%STARTUP_VBS%" (
    del "%STARTUP_VBS%"
    echo ✓ Startup file removed.
) else (
    echo - Startup file not found.
)

echo 2. Removing Registry entry (if any)...
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "BatteryNotification" /f >nul 2>&1
if %errorLevel% equ 0 (
    echo ✓ Registry entry removed.
) else (
    echo - Registry entry not found.
)

echo.
echo 3. Project Files Removal
echo Your project directory is currently: %TARGET_DIR%
echo Do you want to DELETE all project files? (THIS CANNOT BE UNDONE) [Y/N]: 
set /p del_files=

if /i "%del_files%"=="Y" (
    echo Deleting project files...
    rmdir "%TARGET_DIR%" /S /Q
    echo ✓ Project files deleted.
) else (
    echo - Project files kept.
)

echo.
echo =====================================================
echo Uninstallation Complete!
echo =====================================================
echo.
pause
