@echo off
chcp 65001 >nul
title 🤖 Lobe Chat - Tamagotchi IA
color 0B

:menu
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    🤖 LOBE CHAT - TAMAGOTCHI IA              ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  Escolha uma opção para iniciar o Lobe Chat:                ║
echo ║                                                              ║
echo ║  [1] 🚀 Iniciar Simples (apenas terminal)                   ║
echo ║  [2] 🌐 Iniciar Avançado (abre navegador automaticamente)   ║
echo ║  [3] 📖 Ver instruções de uso                               ║
echo ║  [4] ❌ Sair                                                ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
set /p choice="Digite sua escolha (1-4): "

if "%choice%"=="1" goto simple
if "%choice%"=="2" goto advanced
if "%choice%"=="3" goto instructions
if "%choice%"=="4" goto exit
goto menu

:simple
cls
echo.
echo 🚀 Iniciando Lobe Chat (modo simples)...
echo.
call "Iniciar-LobeChat.bat"
goto menu

:advanced
cls
echo.
echo 🌐 Iniciando Lobe Chat (modo avançado)...
echo.
powershell -ExecutionPolicy Bypass -File "Iniciar-LobeChat.ps1"
goto menu

:instructions
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    📖 INSTRUÇÕES DE USO                     ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  1. Escolha uma das opções de inicialização                 ║
echo ║  2. Aguarde o sistema carregar (alguns segundos)            ║
echo ║  3. Acesse: http://localhost:3011                           ║
echo ║  4. Para parar: feche a janela ou pressione Ctrl+C          ║
echo ║                                                              ║
echo ║  💡 Dica: Use a opção 2 para abrir automaticamente          ║
echo ║     o navegador!                                             ║
echo ║                                                              ║
echo ║  📋 Pré-requisitos:                                         ║
echo ║  - Node.js instalado (https://nodejs.org)                   ║
echo ║  - Conexão com internet (primeira vez)                      ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
pause
goto menu

:exit
echo.
echo 👋 Até logo!
timeout /t 2 >nul
exit