@echo off
setlocal

:: Set project directory (parent of scripts folder)
set "PROJECT_DIR=%~dp0..\"
set "SNOOZE_FILE=%PROJECT_DIR%.snooze"

:: Create the snooze file
echo Snooze active > "%SNOOZE_FILE%"
attrib +h "%SNOOZE_FILE%"

echo ==================================================
echo       BATTERY NOTIFICATIONS PAUSED (SNOOZE)
echo ==================================================
echo.
echo Notifications have been silenced.
echo They will resume automatically when you:
echo.
echo   1. Restart your device
echo   2. Run resume_notifications.bat
echo.
pause
