@echo off
rem ============================================================
rem  ShareURL - build a single-file Windows exe with PyInstaller
rem  Output: dist\ShareURL.exe
rem ============================================================
setlocal
cd /d "%~dp0"

echo(
echo === ShareURL build ===
echo(

rem --- 1. Python check -----------------------------------------
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found on PATH.
    echo         Install Python 3.10+ from https://www.python.org/ and try again.
    goto :fail
)

rem --- 2. Dependencies -----------------------------------------
echo [1/4] Installing dependencies ^(PySide6, qrcode, Pillow, PyInstaller^)...
python -m pip install --quiet --disable-pip-version-check -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    goto :fail
)

rem --- 3. Icon pack --------------------------------------------
if exist "assets\icon-source.png" (
    echo [2/4] Generating icon pack from assets\icon-source.png...
    python tools\make_icon.py
) else (
    echo [2/4] No assets\icon-source.png - using existing icon files.
)

rem --- 4. cloudflared reminder ---------------------------------
if exist "cloudflared.exe" (
    echo [3/4] cloudflared.exe found - it will be bundled into the exe.
) else (
    echo [3/4] NOTE: cloudflared.exe not found in this folder.
    echo       The exe will still build, but you must place cloudflared.exe
    echo       next to ShareURL.exe at runtime. See README for the download link.
)

rem --- 5. Build ------------------------------------------------
echo [4/4] Building exe with PyInstaller...
python -m PyInstaller --noconfirm --clean ShareURL.spec
if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    goto :fail
)

echo(
echo === BUILD SUCCESSFUL ===
echo Output: %CD%\dist\ShareURL.exe
echo(
pause
exit /b 0

:fail
echo(
echo === BUILD FAILED ===
echo(
pause
exit /b 1
