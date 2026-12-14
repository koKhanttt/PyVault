@echo off
setlocal

set "ROOT=%~dp0"
set "PYVAULT_WHEEL=%ROOT%pyvault-0.1.0-py3-none-any.whl"
set "PYTHON_EXE="

echo.
echo ==========================================
echo       PyVault Offline Package Installer
echo ==========================================
echo.

if not exist "%PYVAULT_WHEEL%" (
    echo ERROR: PyVault wheel not found.
    goto failed
)

if not exist "%ROOT%pyvault.lock" (
    echo ERROR: pyvault.lock not found.
    goto failed
)

if not exist "%ROOT%wheels" (
    echo ERROR: wheels directory not found.
    goto failed
)

echo [1/3] Detecting Python 3.12...

for /f "delims=" %%P in ('py -3.12 -c "import sys; print(sys.executable)" 2^>nul') do (
    set "PYTHON_EXE=%%P"
)

if not defined PYTHON_EXE (
    echo ERROR: Python 3.12 not found.
    goto failed
)

"%PYTHON_EXE%" -c "import sys, struct; sys.exit(0 if sys.version_info[:2] == (3,12) and struct.calcsize('P') * 8 == 64 else 1)"

if errorlevel 1 (
    echo ERROR: Python 3.12 64-bit is required.
    goto failed
)

echo Python 3.12 64-bit detected.
echo %PYTHON_EXE%
echo.

echo [2/3] Installing PyVault offline...

"%PYTHON_EXE%" -m pip install --user --no-index --find-links "%ROOT%wheels" --upgrade "%PYVAULT_WHEEL%"

if errorlevel 1 goto failed

echo.
echo [3/3] Installing packages offline...
echo.

"%PYTHON_EXE%" -m pyvault install --lock --path "%ROOT%."

if errorlevel 1 goto failed

echo.
echo ==========================================
echo       Installation completed!
echo ==========================================
goto finish

:failed
echo.
echo ==========================================
echo       Installation failed.
echo ==========================================

:finish
echo.
pause
endlocal