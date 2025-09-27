@echo off
chcp 65001 >nul
title Deploy Gratuito - Lobe Chat
color 0F

echo ================================================================
echo              DEPLOY GRATUITO - LOBE CHAT                 
echo ================================================================
echo.

echo OPCOES DE DEPLOY GRATUITO PERMANENTE:
echo.

echo ================================================================
echo                    1. VERCEL (RECOMENDADO)               
echo ================================================================
echo.
echo   VANTAGENS:
echo   - Totalmente gratuito
echo   - Deploy automatico via GitHub
echo   - URL personalizada
echo   - SSL automatico (HTTPS)
echo   - Sem limite de tempo
echo.
echo   COMO FAZER:
echo   1. Crie conta em: https://vercel.com
echo   2. Conecte seu GitHub
echo   3. Faca fork do Lobe Chat
echo   4. Deploy com 1 clique
echo.

echo ================================================================
echo                    2. RAILWAY                            
echo ================================================================
echo.
echo   VANTAGENS:
echo   - 5 dolares gratis por mes
echo   - Suporte a banco de dados
echo   - Deploy via GitHub
echo   - Facil configuracao
echo.
echo   COMO FAZER:
echo   1. Crie conta em: https://railway.app
echo   2. Conecte GitHub
echo   3. Deploy do repositorio
echo.

echo ================================================================
echo                    3. GITHUB PAGES + NETLIFY             
echo ================================================================
echo.
echo   VANTAGENS:
echo   - Totalmente gratuito
echo   - Integracao com GitHub
echo   - Build automatico
echo.
echo   COMO FAZER:
echo   1. Crie conta em: https://netlify.com
echo   2. Conecte repositorio GitHub
echo   3. Configure build: npm run build
echo.

echo ================================================================
echo                    4. FIREBASE HOSTING                   
echo ================================================================
echo.
echo   VANTAGENS:
echo   - Gratuito (ate 10GB/mes)
echo   - CDN global do Google
echo   - SSL automatico (HTTPS)
echo   - Deploy rapido e confiavel
echo   - Integra com outros servicos Google
echo.
echo   COMO FAZER:
echo   1. Crie projeto em: https://firebase.google.com
echo   2. Instale Firebase CLI: npm install -g firebase-tools
echo   3. Login: firebase login
echo   4. Inicializar: firebase init hosting
echo   5. Deploy: firebase deploy
echo.
echo   IDEAL PARA:
echo   - Projetos que precisam de CDN rapido
echo   - Integracao com Google Cloud
echo   - Apps que usam outros servicos Firebase
echo.

echo RECOMENDACAO:
echo.
echo Para uso pessoal: VERCEL (mais facil)
echo Para projetos maiores: RAILWAY (com banco de dados)
echo Para sites estaticos: NETLIFY
echo.

echo Escolha uma opcao:
echo [1] Abrir Vercel
echo [2] Abrir Railway
echo [3] Abrir Netlify
echo [4] Abrir Firebase
echo [5] Ver tutorial detalhado
echo [6] Deploy automatico no Vercel
echo [7] Tutorial Firebase detalhado
echo [8] Deploy automatico no Firebase
echo [0] Sair
echo.

set /p choice="Digite sua escolha (0-8): "

if "%choice%"=="1" goto vercel
if "%choice%"=="2" goto railway
if "%choice%"=="3" goto netlify
if "%choice%"=="4" goto firebase
if "%choice%"=="5" goto tutorial
if "%choice%"=="6" goto auto_deploy
if "%choice%"=="7" goto firebase_tutorial
if "%choice%"=="8" goto firebase_auto_deploy
if "%choice%"=="0" goto exit

echo Opcao invalida!
pause
goto menu

:vercel
echo Abrindo Vercel...
start https://vercel.com
goto end

:railway
echo Abrindo Railway...
start https://railway.app
goto end

:netlify
echo Abrindo Netlify...
start https://netlify.com
goto end

:firebase
echo Abrindo Firebase...
start https://firebase.google.com
goto end

:tutorial
cls
echo ================================================================
echo                  TUTORIAL DETALHADO                      
echo ================================================================
echo.
echo DEPLOY NO VERCEL (PASSO A PASSO):
echo.
echo 1. Acesse: https://vercel.com
echo 2. Clique em 'Sign up' e use sua conta GitHub
echo 3. Autorize o Vercel a acessar seus repositorios
echo 4. Clique em 'New Project'
echo 5. Selecione o repositorio do Lobe Chat
echo 6. Configure:
echo    - Framework Preset: Next.js
echo    - Build Command: npm run build
echo    - Output Directory: .next
echo 7. Clique em 'Deploy'
echo 8. Aguarde o build (2-5 minutos)
echo 9. Sua URL estara pronta!
echo.
echo CONFIGURACOES AVANCADAS:
echo - Variaveis de ambiente em Settings - Environment Variables
echo - Dominio personalizado em Settings - Domains
echo - SSL automatico ja incluido
echo.
pause
goto menu

:auto_deploy
echo Iniciando deploy automatico no Vercel...
echo.
echo Verificando pre-requisitos...

git --version >nul 2>&1
if errorlevel 1 (
    echo Git nao encontrado. Instale em: https://git-scm.com
    pause
    goto menu
)

echo Git encontrado!

if exist "lobe-chat" (
    echo Diretorio Lobe Chat encontrado
    echo.
    echo Para fazer deploy no Vercel:
    echo 1. Faca fork do repositorio oficial:
    echo    https://github.com/lobehub/lobe-chat
    echo.
    echo 2. Ou use o template direto do Vercel:
    echo    https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat
    echo.
    
    set /p open_template="Deseja abrir o template do Vercel? (s/n): "
    if /i "%open_template%"=="s" (
        start https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat
    )
) else (
    echo Diretorio Lobe Chat nao encontrado
    echo Use o template direto do Vercel:
    echo https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat
    start https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat
)

pause
goto menu

:firebase_tutorial
cls
echo ================================================================
echo              TUTORIAL FIREBASE HOSTING DETALHADO              
echo ================================================================
echo.
echo Este tutorial abrira um guia completo em arquivo separado.
echo.
echo O arquivo contem:
echo - Pre-requisitos detalhados
echo - Passo a passo completo
echo - Configuracoes especificas para Lobe Chat
echo - Troubleshooting e solucoes
echo - Comandos uteis
echo.
if exist "TUTORIAL-FIREBASE-HOSTING.md" (
    echo Abrindo tutorial detalhado...
    start notepad "TUTORIAL-FIREBASE-HOSTING.md"
) else (
    echo Arquivo de tutorial nao encontrado!
    echo Abrindo documentacao oficial do Firebase...
    start https://firebase.google.com/docs/hosting
)
echo.
pause
goto menu

:firebase_auto_deploy
cls
echo ================================================================
echo              DEPLOY AUTOMATICO - FIREBASE HOSTING              
echo ================================================================
echo.
echo Este script automatizara todo o processo de deploy no Firebase.
echo.
echo O que sera feito:
echo 1. Verificar pre-requisitos (Node.js, Firebase CLI)
echo 2. Instalar Firebase CLI se necessario
echo 3. Fazer build do Lobe Chat
echo 4. Configurar Firebase Hosting
echo 5. Fazer deploy automatico
echo.
if exist "Deploy-Firebase-LobeChat.bat" (
    echo Iniciando deploy automatico...
    call "Deploy-Firebase-LobeChat.bat"
) else (
    echo Script de deploy automatico nao encontrado!
    echo.
    echo DEPLOY MANUAL:
    echo 1. npm install -g firebase-tools
    echo 2. firebase login
    echo 3. cd lobe-chat
    echo 4. npm run build
    echo 5. firebase init hosting
    echo 6. firebase deploy
    echo.
    echo Abrindo Firebase Console...
    start https://firebase.google.com
)
echo.
pause
goto menu

:exit
echo Ate logo!
exit

:end
echo.
echo Script finalizado!
pause

:menu
goto menu