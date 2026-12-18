<#
.SYNOPSIS
    TextoParaAudio - Conversor de Texto para Audio com Voz Natural
    Suporta Edge TTS (Microsoft Online) e Kokoro (IA Local Offline)
    Possui instalacao automatica de Python e auto-instalacao de dependencias.
#>

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "Studio Vox - Texto para Audio e Transcricao"

function Test-RealPython {
    param([string]$Exe)
    if ([string]::IsNullOrWhiteSpace($Exe)) { return $false }
    if (-not (Test-Path -LiteralPath $Exe)) { return $false }
    if ($Exe -match 'WindowsApps\\python(\d+)?\.exe$') { return $false }
    try {
        $out = & $Exe -c "import sys; print(sys.version_info >= (3, 8))" 2>&1
        if ($LASTEXITCODE -ne 0) { return $false }
        return ("$out" -match 'True')
    } catch {
        return $false
    }
}

$pythonExe = $null
$candidates = New-Object System.Collections.Generic.List[string]

# 1. Instalacoes locais oficiais (priorizando versoes estaveis)
$localRoot = Join-Path $env:LOCALAPPDATA 'Programs\Python'
if (Test-Path $localRoot) {
    foreach ($ver in @('Python312', 'Python311', 'Python310', 'Python313', 'Python314', 'Python3*')) {
        Get-ChildItem -Path $localRoot -Directory -Filter $ver -ErrorAction SilentlyContinue |
            ForEach-Object { $candidates.Add((Join-Path $_.FullName 'python.exe')) }
    }
}
foreach ($root in @($env:ProgramFiles, ${env:ProgramFiles(x86)})) {
    if (-not $root) { continue }
    foreach ($ver in @('Python312', 'Python311', 'Python310', 'Python313', 'Python314', 'Python3*')) {
        Get-ChildItem -Path $root -Directory -Filter $ver -ErrorAction SilentlyContinue |
            ForEach-Object { $candidates.Add((Join-Path $_.FullName 'python.exe')) }
    }
}

# 2. Python gerenciado pelo uv
$uvRoot = Join-Path $env:USERPROFILE 'AppData\Roaming\uv\python'
if (Test-Path $uvRoot) {
    Get-ChildItem -Path $uvRoot -Directory -Filter 'cpython-*' -ErrorAction SilentlyContinue |
        ForEach-Object { $candidates.Add((Join-Path $_.FullName 'python.exe')) }
}

# 3. Launcher oficial py.exe
$candidates.Add((Join-Path $env:LOCALAPPDATA 'Programs\Python\Launcher\py.exe'))
$candidates.Add((Join-Path $env:ProgramFiles 'Python Launcher\py.exe'))

# 4. PATH (somente se o executavel realmente funcionar)
foreach ($cmd in @('python.exe', 'py.exe')) {
    Get-Command $cmd -All -ErrorAction SilentlyContinue |
        ForEach-Object { $candidates.Add($_.Source) }
}

foreach ($c in $candidates) {
    if (Test-RealPython -Exe $c) {
        $pythonExe = $c
        break
    }
}

# ============================================================
#  SE NAO ENCONTRAR PYTHON -> BAIXA E INSTALA A VERSAO MAIS RECENTE
# ============================================================
if (-not $pythonExe) {
    Write-Host "`n========================================================================" -ForegroundColor Cyan
    Write-Host "  [AVISO] Python nao foi encontrado no seu computador!" -ForegroundColor Yellow
    Write-Host "  [*] O Studio Vox vai baixar e instalar a versao oficial mais recente." -ForegroundColor Cyan
    Write-Host "  [*] Buscando link atualizado no site do Python (python.org)..." -ForegroundColor Cyan
    Write-Host "========================================================================`n" -ForegroundColor Cyan

    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $page = Invoke-RestMethod -Uri 'https://www.python.org/downloads/'
        $url = ($page -split '"' | Where-Object { $_ -like 'https://www.python.org/ftp/python/*/python-*-amd64.exe' } | Select-Object -First 1)
        if (-not $url) { $url = 'https://www.python.org/ftp/python/3.14.7/python-3.14.7-amd64.exe' }
        
        $installer = Join-Path $env:TEMP 'python_latest_installer.exe'
        if (Test-Path $installer) { Remove-Item $installer -Force -ErrorAction SilentlyContinue }

        Write-Host "  >> Baixando versao mais recente: $url" -ForegroundColor Green
        (New-Object System.Net.WebClient).DownloadFile($url, $installer)

        Write-Host "  >> Instalando silenciosamente e configurando PATH..." -ForegroundColor Cyan
        $proc = Start-Process -FilePath $installer -ArgumentList "/quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_test=0" -Wait -PassThru
        if (Test-Path $installer) { Remove-Item $installer -Force -ErrorAction SilentlyContinue }

        # Re-escaneia
        if (Test-Path $localRoot) {
            Get-ChildItem -Path $localRoot -Directory -Filter 'Python3*' -ErrorAction SilentlyContinue |
                ForEach-Object {
                    $testExe = Join-Path $_.FullName 'python.exe'
                    if (Test-RealPython -Exe $testExe) {
                        $pythonExe = $testExe
                    }
                }
        }
    } catch {
        Write-Host "[ERRO] Falha no download ou instalacao do Python: $_" -ForegroundColor Red
    }
}

if (-not $pythonExe) {
    Write-Host "[ERRO] Python nao foi encontrado no sistema!" -ForegroundColor Red
    Write-Host "Por favor, instale o Python em https://www.python.org/downloads/ e marque 'Add Python to PATH'." -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair..."
    exit 1
}

$scriptPath = Join-Path $PSScriptRoot "texto_para_audio.py"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[ERRO] Arquivo texto_para_audio.py nao encontrado em $PSScriptRoot!" -ForegroundColor Red
    Read-Host "Pressione Enter para sair..."
    exit 1
}

Write-Host "[INFO] Python ativo: $pythonExe" -ForegroundColor DarkGray

# ============================================================
#  AUTO-VERIFICACAO DE DEPENDENCIAS
# ============================================================
& $pythonExe -c "import numpy, soundfile, edge_tts" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "`n========================================================================" -ForegroundColor Yellow
    Write-Host "  [*] Bibliotecas essenciais ausentes nesta instalacao do Python." -ForegroundColor Yellow
    Write-Host "  [*] Instalando dependencias automaticamente via pip..." -ForegroundColor Cyan
    Write-Host "  [*] (numpy, soundfile, edge-tts, speech_recognition, etc.)" -ForegroundColor Cyan
    Write-Host "========================================================================`n" -ForegroundColor Yellow

    $req = Join-Path $PSScriptRoot "requirements.txt"
    if (Test-Path $req) {
        & $pythonExe -m pip install -r $req
    } else {
        & $pythonExe -m pip install numpy soundfile edge-tts SpeechRecognition gTTS pyttsx3 kokoro-onnx piper-tts pymupdf pypdf
    }
    Write-Host "`n[OK] Dependencias instaladas com sucesso!`n" -ForegroundColor Green
}

# Limpa logs de verificacao/instalacao antes de abrir a interface
Clear-Host

# Executa o conversor passando todos os argumentos
& $pythonExe $scriptPath $args
$exitCode = $LASTEXITCODE

if ($exitCode -ne 0) {
    Write-Host "`n[!] Ocorreu um erro durante a execucao. (codigo $exitCode)" -ForegroundColor Red
    Read-Host "Pressione Enter para sair..."
}
exit $exitCode
