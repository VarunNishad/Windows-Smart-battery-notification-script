@echo off
setlocal

:: Set project directory (parent of scripts folder)
set "PROJECT_DIR=%~dp0..\"
set "SNOOZE_FILE=%PROJECT_DIR%.snooze"

:: Remove the snooze file
if exist "%SNOOZE_FILE%" (
    attrib -h "%SNOOZE_FILE%"
    del "%SNOOZE_FILE%"
    echo Notifications RESUMED.
) else (
    echo Notifications were already active.
)

echo.
echo ==================================================
echo       BATTERY NOTIFICATIONS ACTIVE
echo ==================================================
echo.
pause
