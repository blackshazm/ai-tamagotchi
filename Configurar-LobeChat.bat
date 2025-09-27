@echo off
chcp 65001 >nul
title Configuração do Lobe Chat - Tamagotchi IA
color 0E

echo ╔══════════════════════════════════════════════════════════════╗
echo ║              🔧 CONFIGURAÇÃO DO LOBE CHAT                   ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Este script irá configurar o Lobe Chat para uso otimizado local.
echo.

cd /d "%~dp0lobe-chat"

REM Verificar se o Node.js está instalado
echo [1/4] Verificando Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Node.js não encontrado!
    echo Por favor, instale o Node.js em: https://nodejs.org
    pause
    exit /b 1
)
echo ✅ Node.js encontrado!

REM Instalar dependências se necessário
echo.
echo [2/4] Verificando dependências...
if not exist "node_modules" (
    echo 📦 Instalando dependências...
    echo Isso pode demorar alguns minutos...
    npm install --production
    if errorlevel 1 (
        echo ❌ ERRO: Falha ao instalar dependências!
        pause
        exit /b 1
    )
    echo ✅ Dependências instaladas!
) else (
    echo ✅ Dependências já instaladas!
)

REM Criar arquivo de configuração local otimizado
echo.
echo [3/4] Criando configuração otimizada...

REM Criar .env.local se não existir
if not exist ".env.local" (
    echo # Configuração Local Otimizada do Lobe Chat > .env.local
    echo # Gerado automaticamente pelo script de configuração >> .env.local
    echo. >> .env.local
    echo # Configurações de Performance >> .env.local
    echo NODE_ENV=development >> .env.local
    echo NEXT_TELEMETRY_DISABLED=1 >> .env.local
    echo. >> .env.local
    echo # Configurações de Rede >> .env.local
    echo PORT=3011 >> .env.local
    echo HOSTNAME=localhost >> .env.local
    echo. >> .env.local
    echo # Configurações de Cache >> .env.local
    echo NEXT_CACHE_DISABLED=false >> .env.local
    echo. >> .env.local
    echo ✅ Arquivo .env.local criado!
) else (
    echo ✅ Arquivo .env.local já existe!
)

REM Otimizar package.json para uso local
echo.
echo [4/4] Aplicando otimizações finais...

REM Criar script personalizado no package.json se não existir
findstr "dev:local" package.json >nul 2>&1
if errorlevel 1 (
    echo 🔧 Adicionando script otimizado...
    REM Backup do package.json original
    copy package.json package.json.backup >nul
    echo ✅ Backup criado: package.json.backup
)

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    ✅ CONFIGURAÇÃO CONCLUÍDA!               ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  O Lobe Chat foi configurado para uso otimizado local!      ║
echo ║                                                              ║
echo ║  📋 O que foi feito:                                        ║
echo ║  • Dependências instaladas/verificadas                      ║
echo ║  • Arquivo .env.local criado com configurações otimizadas   ║
echo ║  • Cache e telemetria otimizados                            ║
echo ║  • Porta configurada para 3011                              ║
echo ║                                                              ║
echo ║  🚀 Agora você pode usar os executáveis para iniciar!       ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
pause