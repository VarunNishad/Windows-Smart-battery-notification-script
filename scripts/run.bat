@echo off
:: 1. Navigate to the project root (one level up from scripts folder)
cd /d "%~dp0.."

:: 2. Create a debug log to confirm this file actually ran
echo %date% %time% - Batch file started >> debug_bat.txt

:: 3. Run the Python script from the src folder
::    Redirection saves error messages to 'startup_error.txt' in the project root.
::    Using 'pythonw' ensures no console window pops up.
pythonw src\battery_notification.py > startup_error.txt 2>&1

:: 4. If Python crashed, log it.
if %errorlevel% neq 0 (
    echo %date% %time% - Python script crashed or failed to start >> debug_bat.txt
)