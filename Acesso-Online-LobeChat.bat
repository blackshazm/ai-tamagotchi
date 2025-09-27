@echo off
chcp 65001 >nul
title 🌐 Lobe Chat - Acesso Online (ngrok)
color 0D

echo ╔══════════════════════════════════════════════════════════════╗
echo ║            🌐 LOBE CHAT - ACESSO ONLINE (NGROK)             ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo [1/4] Verificando se o ngrok está instalado...

REM Verificar se ngrok está instalado
ngrok version >nul 2>&1
if errorlevel 1 (
    echo ❌ ngrok não encontrado!
    echo.
    echo 📥 INSTALAÇÃO DO NGROK:
    echo 1. Acesse: https://ngrok.com/download
    echo 2. Baixe o ngrok para Windows
    echo 3. Extraia o arquivo ngrok.exe
    echo 4. Coloque o ngrok.exe em uma pasta no PATH
    echo    (ou na mesma pasta deste script)
    echo.
    echo 🔑 CONFIGURAÇÃO (GRATUITA):
    echo 1. Crie conta gratuita em: https://ngrok.com/signup
    echo 2. Copie seu token de autenticação
    echo 3. Execute: ngrok authtoken SEU_TOKEN
    echo.
    pause
    exit /b 1
)

echo ✅ ngrok encontrado!

echo.
echo [2/4] Verificando se o Lobe Chat está rodando...

REM Verificar se a porta 3011 está em uso
netstat -an | findstr ":3011" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Lobe Chat não está rodando na porta 3011
    echo.
    echo 🚀 INICIANDO LOBE CHAT PRIMEIRO...
    echo.
    
    cd /d "%~dp0lobe-chat"
    
    REM Verificar Node.js
    node --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ ERRO: Node.js não encontrado!
        pause
        exit /b 1
    )
    
    REM Verificar dependências
    if not exist "node_modules" (
        echo 📦 Instalando dependências...
        npm install
    )
    
    echo Iniciando Lobe Chat em background...
    start /min cmd /c "npm run dev -- -p 3011"
    
    echo Aguardando Lobe Chat inicializar...
    timeout /t 10 >nul
) else (
    echo ✅ Lobe Chat já está rodando!
)

echo.
echo [3/4] Criando túnel ngrok...
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    🌐 TÚNEL CRIADO!                         ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  🔗 URL PÚBLICA será exibida abaixo                         ║
echo ║  📱 Use esta URL no seu celular/qualquer lugar              ║
echo ║                                                              ║
echo ║  💡 IMPORTANTE:                                              ║
echo ║  • URL é temporária (8 horas na versão gratuita)            ║
echo ║  • Nova URL a cada execução                                  ║
echo ║  • Para parar: Ctrl+C                                       ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo [4/4] Iniciando túnel ngrok...
echo.

REM Criar túnel ngrok
ngrok http 3011

pause