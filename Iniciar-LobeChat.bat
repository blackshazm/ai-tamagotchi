@echo off
title Lobe Chat - Tamagotchi IA
color 0A

echo ========================================
echo    LOBE CHAT - TAMAGOTCHI IA
echo ========================================
echo.
echo Iniciando o Lobe Chat...
echo.
echo Aguarde alguns segundos para o sistema carregar...
echo Depois acesse: http://localhost:3011
echo.
echo Para parar o sistema, feche esta janela ou pressione Ctrl+C
echo ========================================
echo.

cd /d "%~dp0lobe-chat"

REM Verificar se o Node.js está instalado
node --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Node.js nao encontrado!
    echo Por favor, instale o Node.js em: https://nodejs.org
    pause
    exit /b 1
)

REM Verificar se as dependências estão instaladas
if not exist "node_modules" (
    echo Instalando dependencias pela primeira vez...
    echo Isso pode demorar alguns minutos...
    npm install
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)

REM Iniciar o Lobe Chat
echo Iniciando Lobe Chat em http://localhost:3011...
echo.
npm run dev -- -p 3011

pause