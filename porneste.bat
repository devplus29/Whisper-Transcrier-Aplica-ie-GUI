@echo off
chcp 65001 >nul
setlocal

echo ===========================================
echo   Whisper Transcrier - cu Invatare
echo ===========================================
echo.

REM Verifica Python
where python >nul 2>nul
if errorlevel 1 (
    echo [EROARE] Python nu a fost gasit in PATH!
    echo Instaleaza Python si bifeaza "Add to PATH":
    echo https://python.org/downloads
    pause
    exit /b 1
)

echo Python detectat:
python --version
echo.

REM Verifica dependente
echo Verificare dependente...
python -c "import torch" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Instalare dependente...
    python -m pip install -U pip setuptools wheel
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [EROARE] Nu s-au putut instala dependentele!
        pause
        exit /b 1
    )
)

echo Dependente OK
echo.
echo ===========================================
echo Pornire aplicatie...
echo ===========================================
echo.

python main.py

if errorlevel 1 (
    echo.
    echo [EROARE] Aplicatia s-a inchis cu erori!
    pause
)

endlocal
exit /b 0