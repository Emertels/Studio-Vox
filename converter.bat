@echo off
chcp 65001 >nul 2>&1
title Studio Vox - Texto para Audio ^& Transcricao
setlocal EnableDelayedExpansion

rem ============================================================
rem  STUDIO VOX v2.0 - LAUNCHER INTELIGENTE
rem  1. Detecta instalacao existente do Python (prioriza estaveis).
rem  2. Se nao encontrar Python, baixa e instala a versao mais
rem     recente oficial do python.org de forma 100% automatica.
rem  3. Verifica e instala dependencias pendentes (numpy, etc.).
rem  4. Inicia o Studio Vox sem que o usuario precise configurar nada.
rem ============================================================

set "PYTHON_EXE="

rem --- 1. Busca Python instalado localmente (priorizando 3.12, 3.11, 3.10) ---
for %%V in (Python312 Python311 Python310 Python313 Python314 Python3*) do (
    if exist "%LOCALAPPDATA%\Programs\Python\%%V\python.exe" (
        call :try_candidate "%LOCALAPPDATA%\Programs\Python\%%V\python.exe"
        if defined PYTHON_EXE goto :verificar_deps
    )
    if exist "%ProgramFiles%\%%V\python.exe" (
        call :try_candidate "%ProgramFiles%\%%V\python.exe"
        if defined PYTHON_EXE goto :verificar_deps
    )
)

rem --- 2. Busca Python gerenciado por uv ---
for /d %%D in ("%USERPROFILE%\AppData\Roaming\uv\python\cpython-*") do (
    if exist "%%D\python.exe" (
        call :try_candidate "%%D\python.exe"
        if defined PYTHON_EXE goto :verificar_deps
    )
)

rem --- 3. Launcher oficial py.exe ---
if exist "%LOCALAPPDATA%\Programs\Python\Launcher\py.exe" (
    call :try_candidate "%LOCALAPPDATA%\Programs\Python\Launcher\py.exe"
    if defined PYTHON_EXE goto :verificar_deps
)
if exist "%ProgramFiles%\Python Launcher\py.exe" (
    call :try_candidate "%ProgramFiles%\Python Launcher\py.exe"
    if defined PYTHON_EXE goto :verificar_deps
)

rem --- 4. PATH do sistema (rejeita stubs vazios da Windows Store) ---
for /f "delims=" %%I in ('where python.exe 2^>nul') do (
    call :try_candidate "%%I"
    if defined PYTHON_EXE goto :verificar_deps
)
for /f "delims=" %%I in ('where py.exe 2^>nul') do (
    call :try_candidate "%%I"
    if defined PYTHON_EXE goto :verificar_deps
)

rem ============================================================
rem  NENHUM PYTHON ENCONTRADO -> INSTALACAO AUTOMATICA DINAMICA
rem ============================================================
:instalar_python
echo.
echo ========================================================================
echo   [AVISO] Python nao foi encontrado no seu computador!
echo   [*] O Studio Vox vai baixar e instalar a versao oficial mais recente.
echo   [*] Buscando link atualizado no site do Python (python.org)...
echo ========================================================================
echo.

set "PY_INSTALLER=%TEMP%\python_latest_installer.exe"
if exist "!PY_INSTALLER!" del /f /q "!PY_INSTALLER!" >nul 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; " ^
    "$page = Invoke-RestMethod -Uri 'https://www.python.org/downloads/'; " ^
    "$url = ($page -split '\"' | Where-Object { $_ -like 'https://www.python.org/ftp/python/*/python-*-amd64.exe' } | Select-Object -First 1); " ^
    "if (-not $url) { $url = 'https://www.python.org/ftp/python/3.14.7/python-3.14.7-amd64.exe' }; " ^
    "Write-Host '  >> Baixando versao mais recente:' $url; " ^
    "(New-Object System.Net.WebClient).DownloadFile($url, '%TEMP%\python_latest_installer.exe')"

if not exist "!PY_INSTALLER!" (
    echo.
    echo [ERRO] Falha ao baixar o instalador oficial do Python.
    echo Por favor, acesse https://www.python.org/downloads/ e instale manualmente
    echo marcando a opcao 'Add Python to PATH'.
    echo.
    pause
    exit /b 1
)

echo.
echo   [*] Instalando o Python silenciosamente e configurando o PATH...
echo   [*] Aguarde alguns instantes ate a conclusao da instalacao...
echo.
"!PY_INSTALLER!" /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_test=0
del /f /q "!PY_INSTALLER!" >nul 2>&1

rem Re-escaneia as pastas padroes onde o instalador oficial colocou o Python
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%D\python.exe" (
        call :try_candidate "%%D\python.exe"
        if defined PYTHON_EXE goto :verificar_deps
    )
)

echo [ERRO] Nao foi possivel localizar o Python recem instalado.
echo Tente reiniciar o terminal ou instale manualmente via https://www.python.org/downloads/
pause
exit /b 1

:try_candidate
if "%~1"=="" exit /b 0
if not exist "%~1" exit /b 0
rem Valida se o executavel roda e se a versao eh >= 3.8
"%~1" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if errorlevel 1 exit /b 0
set "PYTHON_EXE=%~1"
exit /b 0

rem ============================================================
rem  VERIFICACAO AUTOMATICA DE DEPENDENCIAS (AUTO-HEALING)
rem ============================================================
:verificar_deps
echo [INFO] Python ativo: %PYTHON_EXE%

rem Testa se os modulos principais estao presentes
"%PYTHON_EXE%" -c "import numpy, soundfile, edge_tts" >nul 2>&1
if errorlevel 1 (
    echo.
    echo ========================================================================
    echo   [*] Bibliotecas essenciais ausentes nesta instalacao do Python.
    echo   [*] Instalando dependencias automaticamente via pip...
    echo   [*] (numpy, soundfile, edge-tts, speech_recognition, kokoro, etc.)
    echo   [*] Isso acontece apenas uma vez neste computador. Aguarde...
    echo ========================================================================
    echo.
    "%PYTHON_EXE%" -m pip install --upgrade pip >nul 2>&1
    if exist "%~dp0requirements.txt" (
        "%PYTHON_EXE%" -m pip install -r "%~dp0requirements.txt"
    ) else (
        "%PYTHON_EXE%" -m pip install numpy soundfile edge-tts SpeechRecognition gTTS pyttsx3 kokoro-onnx piper-tts pymupdf pypdf
    )
    echo.
    echo [OK] Dependencias instaladas com sucesso!
    echo.
)

rem ============================================================
rem  EXECUCAO DO SCRIPT PRINCIPAL
rem ============================================================
:executar
"%PYTHON_EXE%" "%~dp0texto_para_audio.py" %*
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" (
    echo.
    echo [!] Ocorreu um erro durante a execucao. (codigo %EXIT_CODE%)
    pause
)
endlocal & exit /b %EXIT_CODE%