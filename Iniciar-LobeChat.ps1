# Script PowerShell para iniciar o Lobe Chat
param(
    [switch]$NoBrowser,
    [int]$Port = 3011
)

# Configurar console
$Host.UI.RawUI.WindowTitle = "Lobe Chat - Tamagotchi IA"
Clear-Host

Write-Host "========================================" -ForegroundColor Green
Write-Host "    LOBE CHAT - TAMAGOTCHI IA" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Iniciando o Lobe Chat..." -ForegroundColor Yellow
Write-Host ""

# Verificar se estamos no diretório correto
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$lobeChatPath = Join-Path $scriptPath "lobe-chat"

if (-not (Test-Path $lobeChatPath)) {
    Write-Host "ERRO: Diretório lobe-chat não encontrado!" -ForegroundColor Red
    Write-Host "Certifique-se de que o script está na pasta correta." -ForegroundColor Red
    Read-Host "Pressione Enter para sair"
    exit 1
}

Set-Location $lobeChatPath

# Verificar Node.js
try {
    $nodeVersion = node --version 2>$null
    Write-Host "Node.js encontrado: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "ERRO: Node.js não encontrado!" -ForegroundColor Red
    Write-Host "Por favor, instale o Node.js em: https://nodejs.org" -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair"
    exit 1
}

# Verificar dependências
if (-not (Test-Path "node_modules")) {
    Write-Host "Instalando dependências pela primeira vez..." -ForegroundColor Yellow
    Write-Host "Isso pode demorar alguns minutos..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERRO: Falha ao instalar dependências!" -ForegroundColor Red
        Read-Host "Pressione Enter para sair"
        exit 1
    }
}

# URL do aplicativo
$url = "http://localhost:$Port"

Write-Host "Iniciando Lobe Chat em: $url" -ForegroundColor Green
Write-Host ""
Write-Host "Aguarde alguns segundos para o sistema carregar..." -ForegroundColor Yellow
Write-Host "Para parar o sistema, feche esta janela ou pressione Ctrl+C" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Iniciar o servidor em background e abrir navegador após alguns segundos
$job = Start-Job -ScriptBlock {
    param($path, $port)
    Set-Location $path
    npm run dev -- -p $port
} -ArgumentList $lobeChatPath, $Port

# Aguardar alguns segundos e abrir navegador
if (-not $NoBrowser) {
    Start-Sleep -Seconds 8
    Write-Host "Abrindo navegador..." -ForegroundColor Green
    Start-Process $url
}

# Aguardar o job terminar
Wait-Job $job
Receive-Job $job
Remove-Job $job