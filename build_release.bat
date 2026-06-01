@echo off
setlocal enabledelayedexpansion
echo ============================================================
echo      AI Document Preprocessor Production Release Builder
echo ============================================================
echo.

:: ============================================================
:: [1/6] Clean old build artifacts — NEVER delete .spec files
:: ============================================================
echo [1/6] Cleaning old build artifacts (preserving .spec files)...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist release rmdir /s /q release
if exist app.zip del /f /q app.zip
:: NOTE: We intentionally do NOT delete AI-Document-Preprocessor.spec
:: It contains critical packaging configuration (datas, hidden imports, etc.)

:: ============================================================
:: [2/6] Install / update dependencies
:: ============================================================
echo.
echo [2/6] Installing requirements...
python -m pip install --upgrade pip || goto :fail
python -m pip install -r requirements.txt python-docx mammoth python-pptx openpyxl pandas pyinstaller Pillow || goto :fail

:: ============================================================
:: [3/6] Regenerate spec if missing, then build executable
:: ============================================================
echo.
echo [3/6] Building standalone executable with PyInstaller...

if not exist "AI-Document-Preprocessor.spec" (
    echo [INFO] AI-Document-Preprocessor.spec not found. Auto-generating from scratch...
    python -m PyInstaller ^
        --name "AI-Document-Preprocessor" ^
        --onefile ^
        --windowed ^
        --noconsole ^
        --icon "icon.ico" ^
        --add-data "services;services" ^
        --add-data "ui;ui" ^
        --add-data "assets;assets" ^
        --collect-all tiktoken ^
        --collect-all flet ^
        --collect-all pymupdf ^
        --collect-all markitdown ^
        --collect-all magika ^
        --hidden-import docx ^
        --hidden-import pptx ^
        --hidden-import openpyxl ^
        --hidden-import pandas ^
        --hidden-import mammoth ^
        --hidden-import onnxruntime ^
        app.py || goto :fail

    if not exist "AI-Document-Preprocessor.spec" (
        echo [ERROR] Spec auto-generation failed — AI-Document-Preprocessor.spec was not created!
        goto :fail
    )
    echo [INFO] Spec file generated successfully: AI-Document-Preprocessor.spec
) else (
    echo [INFO] Using existing AI-Document-Preprocessor.spec
    python -m PyInstaller --noconfirm --clean AI-Document-Preprocessor.spec || goto :fail
)

if not exist "dist\AI-Document-Preprocessor.exe" (
    echo [ERROR] dist\AI-Document-Preprocessor.exe was not generated!
    goto :fail
)
echo [INFO] Standalone executable built: dist\AI-Document-Preprocessor.exe

:: ============================================================
:: [4/6] Package standalone EXE into ZIP archive for installer
:: ============================================================
echo.
echo [4/6] Packaging standalone executable into ZIP archive...
python -c "import zipfile, os; z = zipfile.ZipFile('app.zip', 'w', zipfile.ZIP_DEFLATED); z.write('dist/AI-Document-Preprocessor.exe', 'AI-Document-Preprocessor.exe'); z.close(); print('Packaged dist/AI-Document-Preprocessor.exe -> app.zip')" || goto :fail

if not exist app.zip (
    echo [ERROR] app.zip was not generated!
    goto :fail
)

:: ============================================================
:: [5/6] Build GUI Installer Wizard (also preserves its spec)
:: ============================================================
echo.
echo [5/6] Building GUI installer wizard...
if not exist "AI-Document-Preprocessor-Setup.spec" (
    echo [INFO] Generating installer spec on the fly...
)
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name "AI-Document-Preprocessor-Setup" ^
    --icon "icon.ico" ^
    --add-data "app.zip;." ^
    --clean installer.py || goto :fail

if not exist "dist\AI-Document-Preprocessor-Setup.exe" (
    echo [ERROR] dist\AI-Document-Preprocessor-Setup.exe was not generated!
    goto :fail
)
echo [INFO] Installer wizard built: dist\AI-Document-Preprocessor-Setup.exe

:: ============================================================
:: [6/6] Assemble release packages
:: ============================================================
echo.
echo [6/6] Assembling release packages...
if not exist release mkdir release

echo Creating Portable Build folder...
if exist "release\AI-Document-Preprocessor-Portable" rmdir /s /q "release\AI-Document-Preprocessor-Portable"
mkdir "release\AI-Document-Preprocessor-Portable"
copy "dist\AI-Document-Preprocessor.exe"  "release\AI-Document-Preprocessor-Portable\AI-Document-Preprocessor.exe" || goto :fail
copy "README.md"                           "release\AI-Document-Preprocessor-Portable\README.md"                    || goto :fail
copy "LICENSE"                             "release\AI-Document-Preprocessor-Portable\LICENSE"                       || goto :fail
copy "requirements.txt"                    "release\AI-Document-Preprocessor-Portable\requirements.txt"              || goto :fail

move /y "dist\AI-Document-Preprocessor-Setup.exe" "release\AI-Document-Preprocessor-Setup.exe" || goto :fail

echo Cleaning temporary build files...
if exist app.zip del /f /q app.zip

:: ============================================================
:: Release Package Integrity Check
:: ============================================================
echo.
echo [INFO] Verifying release package integrity...

if not exist "dist\AI-Document-Preprocessor.exe" (
    echo [ERROR] Standalone executable missing from dist/
    goto :fail
)
if not exist "release\AI-Document-Preprocessor-Setup.exe" (
    echo [ERROR] Setup installer missing from release/
    goto :fail
)
if not exist "release\AI-Document-Preprocessor-Portable\AI-Document-Preprocessor.exe" (
    echo [ERROR] Portable EXE missing from release/AI-Document-Preprocessor-Portable/
    goto :fail
)
echo [INFO] All release packages verified successfully.

:: ============================================================
:: Smoke Test — Launch packaged EXE and confirm it stays alive
:: ============================================================
echo.
echo [INFO] Running smoke test on packaged executable...
start "" "dist\AI-Document-Preprocessor.exe"

:: Wait ~15 seconds for UI to initialize (using ping instead of timeout for CI compatibility)
ping 127.0.0.1 -n 16 >nul

:: Check the process is still running
tasklist /fi "imagename eq AI-Document-Preprocessor.exe" | find "AI-Document-Preprocessor" >nul
if %errorlevel% neq 0 (
    echo [ERROR] Smoke test FAILED! Packaged executable crashed or exited on startup.
    goto :fail
)

:: Gracefully kill after smoke test passes
tasklist /fi "imagename eq AI-Document-Preprocessor.exe" | find "AI-Document-Preprocessor" >nul
if %errorlevel% equ 0 (
    taskkill /f /im "AI-Document-Preprocessor.exe" >nul 2>&1
)
echo [SUCCESS] Smoke test PASSED — executable launched and is running.

:: ============================================================
:: Final Build Summary
:: ============================================================
echo.
echo ============================================================
echo                  RELEASE INTEGRITY AUDIT
echo ============================================================
echo.
echo Packaging:    PASS  (dist\AI-Document-Preprocessor.exe)
echo Installer:    PASS  (release\AI-Document-Preprocessor-Setup.exe)
echo Portable:     PASS  (release\AI-Document-Preprocessor-Portable\)
echo Startup:      PASS  (smoke test passed)
echo.
echo BUILD SUCCESSFUL
echo ============================================================
exit /b 0

:fail
echo.
echo ============================================================
echo                       BUILD FAILED
echo ============================================================
if exist app.zip del /f /q app.zip
exit /b 1
