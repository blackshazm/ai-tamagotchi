# Script PowerShell para acesso online via ngrok
param(
    [switch]$InstallNgrok,
    [string]$AuthToken = ""
)

# Configurar console
$Host.UI.RawUI.WindowTitle = "🌐 Lobe Chat - Acesso Online"
Clear-Host

Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║            🌐 LOBE CHAT - ACESSO ONLINE (NGROK)             ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Função para instalar ngrok
function Install-Ngrok {
    Write-Host "📥 Instalando ngrok..." -ForegroundColor Yellow
    
    $ngrokUrl = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"
    $tempPath = "$env:TEMP\ngrok.zip"
    $extractPath = "$env:TEMP\ngrok"
    
    try {
        # Download ngrok
        Write-Host "Baixando ngrok..." -ForegroundColor Yellow
        Invoke-WebRequest -Uri $ngrokUrl -OutFile $tempPath
        
        # Extrair
        Write-Host "Extraindo ngrok..." -ForegroundColor Yellow
        Expand-Archive -Path $tempPath -DestinationPath $extractPath -Force
        
        # Mover para pasta do script
        $scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
        Copy-Item "$extractPath\ngrok.exe" "$scriptPath\ngrok.exe" -Force
        
        # Limpar arquivos temporários
        Remove-Item $tempPath -Force
        Remove-Item $extractPath -Recurse -Force
        
        Write-Host "✅ ngrok instalado com sucesso!" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "❌ Erro ao instalar ngrok: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Verificar se ngrok está disponível
Write-Host "[1/5] Verificando ngrok..." -ForegroundColor Yellow

$ngrokPath = Get-Command ngrok -ErrorAction SilentlyContinue
if (-not $ngrokPath) {
    # Verificar se existe na pasta do script
    $scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
    $localNgrok = Join-Path $scriptPath "ngrok.exe"
    
    if (Test-Path $localNgrok) {
        $ngrokPath = $localNgrok
    } else {
        Write-Host "❌ ngrok não encontrado!" -ForegroundColor Red
        Write-Host ""
        Write-Host "🔧 OPÇÕES:" -ForegroundColor Cyan
        Write-Host "1. Instalar automaticamente (recomendado)" -ForegroundColor White
        Write-Host "2. Instalar manualmente" -ForegroundColor White
        Write-Host ""
        
        $choice = Read-Host "Escolha (1 ou 2)"
        
        if ($choice -eq "1") {
            if (Install-Ngrok) {
                $ngrokPath = Join-Path $scriptPath "ngrok.exe"
            } else {
                exit 1
            }
        } else {
            Write-Host ""
            Write-Host "📥 INSTALAÇÃO MANUAL:" -ForegroundColor Cyan
            Write-Host "1. Acesse: https://ngrok.com/download" -ForegroundColor White
            Write-Host "2. Baixe ngrok para Windows" -ForegroundColor White
            Write-Host "3. Extraia ngrok.exe para esta pasta ou PATH" -ForegroundColor White
            Write-Host ""
            Read-Host "Pressione Enter após instalar"
            exit 1
        }
    }
}

Write-Host "✅ ngrok encontrado!" -ForegroundColor Green

# Verificar autenticação
Write-Host ""
Write-Host "[2/5] Verificando autenticação..." -ForegroundColor Yellow

if ($AuthToken) {
    Write-Host "Configurando token de autenticação..." -ForegroundColor Yellow
    & $ngrokPath authtoken $AuthToken
}

# Verificar se Lobe Chat está rodando
Write-Host ""
Write-Host "[3/5] Verificando Lobe Chat..." -ForegroundColor Yellow

$lobeChatRunning = Get-NetTCPConnection -LocalPort 3011 -ErrorAction SilentlyContinue
if (-not $lobeChatRunning) {
    Write-Host "⚠️ Lobe Chat não está rodando. Iniciando..." -ForegroundColor Yellow
    
    $scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
    $lobeChatPath = Join-Path $scriptPath "lobe-chat"
    
    if (Test-Path $lobeChatPath) {
        Set-Location $lobeChatPath
        
        # Iniciar Lobe Chat em background
        $job = Start-Job -ScriptBlock {
            param($path)
            Set-Location $path
            npm run dev -- -p 3011
        } -ArgumentList $lobeChatPath
        
        Write-Host "Aguardando Lobe Chat inicializar..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    } else {
        Write-Host "❌ Pasta lobe-chat não encontrada!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✅ Lobe Chat já está rodando!" -ForegroundColor Green
}

# Criar túnel ngrok
Write-Host ""
Write-Host "[4/5] Criando túnel ngrok..." -ForegroundColor Yellow

Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║                    🌐 TÚNEL ATIVO!                          ║" -ForegroundColor Green
Write-Host "╠══════════════════════════════════════════════════════════════╣" -ForegroundColor Green
Write-Host "║                                                              ║" -ForegroundColor Green
Write-Host "║  🔗 URL PÚBLICA será exibida abaixo                         ║" -ForegroundColor Green
Write-Host "║  📱 Use esta URL em qualquer lugar do mundo                 ║" -ForegroundColor Green
Write-Host "║                                                              ║" -ForegroundColor Green
Write-Host "║  💡 IMPORTANTE:                                              ║" -ForegroundColor Green
Write-Host "║  • URL temporária (8h na versão gratuita)                   ║" -ForegroundColor Green
Write-Host "║  • Para parar: Ctrl+C                                       ║" -ForegroundColor Green
Write-Host "║                                                              ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""

Write-Host "[5/5] Iniciando túnel..." -ForegroundColor Yellow
Write-Host ""

# Executar ngrok
& $ngrokPath http 3011