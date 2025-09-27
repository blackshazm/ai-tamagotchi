@echo off
chcp 65001 >nul
title 📱 Acesso Online - Lobe Chat
color 0B

:menu
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║              📱 ACESSO ONLINE - LOBE CHAT                   ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 🌐 Escolha como acessar o Lobe Chat do seu celular:
echo.

echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    OPÇÕES DISPONÍVEIS                       ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║                                                              ║
echo ║  [1] 🏠 Acesso Local (WiFi)                                 ║
echo ║      └─ Mesmo WiFi, acesso instantâneo                      ║
echo ║                                                              ║
echo ║  [2] 🌍 Acesso Online (ngrok)                               ║
echo ║      └─ Qualquer lugar, internet necessária                 ║
echo ║                                                              ║
echo ║  [3] ☁️ Deploy Permanente (Vercel/Railway)                  ║
echo ║      └─ Hospedagem gratuita na nuvem                        ║
echo ║                                                              ║
echo ║  [4] ⚙️ Configurar Lobe Chat                                ║
echo ║      └─ Otimizar configurações                               ║
echo ║                                                              ║
echo ║  [5] 📖 Ver Status dos Serviços                             ║
echo ║      └─ Verificar o que está rodando                        ║
echo ║                                                              ║
echo ║  [6] 🆘 Ajuda e Troubleshooting                             ║
echo ║      └─ Resolver problemas comuns                           ║
echo ║                                                              ║
echo ║  [0] ❌ Sair                                                 ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

set /p choice="Digite sua escolha (0-6): "

if "%choice%"=="1" goto wifi_access
if "%choice%"=="2" goto online_access
if "%choice%"=="3" goto deploy_options
if "%choice%"=="4" goto configure
if "%choice%"=="5" goto status
if "%choice%"=="6" goto help
if "%choice%"=="0" exit
goto menu

:wifi_access
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    🏠 ACESSO LOCAL (WiFi)                   ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 📱 Para acessar do celular na mesma rede WiFi:
echo.

echo 🔍 Descobrindo seu IP local...
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr "IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do (
        set LOCAL_IP=%%b
    )
)

echo ✅ Seu IP local: %LOCAL_IP%
echo.
echo 🚀 Iniciando Lobe Chat para acesso local...
echo.

call "Acesso-WiFi-LobeChat.bat"
pause
goto menu

:online_access
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                   🌍 ACESSO ONLINE (ngrok)                  ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 🌐 Para acessar de qualquer lugar com internet:
echo.

echo [1] Usar script simples (.bat)
echo [2] Usar script avançado (.ps1)
echo [0] Voltar
echo.

set /p online_choice="Escolha (0-2): "

if "%online_choice%"=="1" (
    call "Acesso-Online-LobeChat.bat"
) else if "%online_choice%"=="2" (
    powershell -ExecutionPolicy Bypass -File "Acesso-Online-LobeChat.ps1"
) else if "%online_choice%"=="0" (
    goto menu
)

pause
goto menu

:deploy_options
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                ☁️ DEPLOY PERMANENTE GRATUITO                ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

call "Deploy-Gratuito-LobeChat.bat"
pause
goto menu

:configure
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    ⚙️ CONFIGURAR LOBE CHAT                  ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

call "Configurar-LobeChat.bat"
pause
goto menu

:status
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                  📊 STATUS DOS SERVIÇOS                     ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🔍 Verificando serviços em execução...
echo.

echo 📡 Backend (Porta 8000):
netstat -an | findstr ":8000" >nul
if %errorlevel%==0 (
    echo ✅ Backend rodando em http://localhost:8000
) else (
    echo ❌ Backend não está rodando
)

echo.
echo 🤖 Lobe Chat (Porta 3011):
netstat -an | findstr ":3011" >nul
if %errorlevel%==0 (
    echo ✅ Lobe Chat rodando em http://localhost:3011
) else (
    echo ❌ Lobe Chat não está rodando
)

echo.
echo 🧠 Ollama (Porta 11434):
netstat -an | findstr ":11434" >nul
if %errorlevel%==0 (
    echo ✅ Ollama rodando em http://localhost:11434
) else (
    echo ❌ Ollama não está rodando
)

echo.
echo 🌐 IP Local para acesso WiFi:
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr "IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do (
        echo 📱 http://%%b:3011
    )
)

echo.
pause
goto menu

:help
cls
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                  🆘 AJUDA E TROUBLESHOOTING                 ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🔧 PROBLEMAS COMUNS E SOLUÇÕES:
echo.

echo ❓ Lobe Chat não abre no celular (WiFi):
echo   • Verifique se está na mesma rede WiFi
echo   • Desative firewall temporariamente
echo   • Use IP correto: http://SEU_IP:3011
echo.

echo ❓ ngrok não funciona:
echo   • Instale: https://ngrok.com/download
echo   • Crie conta gratuita em https://ngrok.com
echo   • Configure authtoken: ngrok authtoken SEU_TOKEN
echo.

echo ❓ Deploy falha:
echo   • Verifique se tem conta no GitHub
echo   • Fork do repositório Lobe Chat
echo   • Configure variáveis de ambiente
echo.

echo ❓ Porta já em uso:
echo   • Feche outros serviços na porta 3011
echo   • Use: netstat -ano | findstr :3011
echo   • Mate processo: taskkill /PID NUMERO /F
echo.

echo ❓ Node.js não encontrado:
echo   • Instale: https://nodejs.org
echo   • Reinicie o terminal
echo   • Verifique: node --version
echo.

echo 📚 DOCUMENTAÇÃO COMPLETA:
echo   • Leia: COMO-USAR-LOBE-CHAT.md
echo   • GitHub: https://github.com/lobehub/lobe-chat
echo.

pause
goto menu