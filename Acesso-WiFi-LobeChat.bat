@echo off
chcp 65001 >nul
title 📱 Lobe Chat - Acesso WiFi
color 0C

echo ╔══════════════════════════════════════════════════════════════╗
echo ║              📱 LOBE CHAT - ACESSO VIA WIFI                 ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM Descobrir IP local
echo [1/3] Descobrindo seu IP local...
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr "IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do (
        set LOCAL_IP=%%b
        goto :found_ip
    )
)

:found_ip
echo ✅ IP Local encontrado: %LOCAL_IP%
echo.

echo [2/3] Configurando Lobe Chat para acesso via WiFi...
cd /d "%~dp0lobe-chat"

REM Verificar se o Node.js está instalado
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Node.js não encontrado!
    echo Por favor, instale o Node.js em: https://nodejs.org
    pause
    exit /b 1
)

REM Verificar dependências
if not exist "node_modules" (
    echo 📦 Instalando dependências...
    npm install
    if errorlevel 1 (
        echo ❌ ERRO: Falha ao instalar dependências!
        pause
        exit /b 1
    )
)

echo.
echo [3/3] Iniciando Lobe Chat com acesso WiFi...
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    📱 ACESSO CONFIGURADO!                   ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  🏠 Acesso Local (seu computador):                          ║
echo ║     http://localhost:3011                                    ║
echo ║                                                              ║
echo ║  📱 Acesso WiFi (celular/tablet):                           ║
echo ║     http://%LOCAL_IP%:3011                                   ║
echo ║                                                              ║
echo ║  💡 IMPORTANTE:                                              ║
echo ║  • Celular deve estar na MESMA rede WiFi                    ║
echo ║  • Pode ser necessário desabilitar firewall                 ║
echo ║  • Para parar: Ctrl+C ou feche esta janela                  ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM Iniciar com host 0.0.0.0 para aceitar conexões externas
npm run dev -- -p 3011 -H 0.0.0.0

pause