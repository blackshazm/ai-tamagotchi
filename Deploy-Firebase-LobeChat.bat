@echo off
chcp 65001 >nul
title Deploy Lobe Chat - Firebase Hosting

echo.
echo ===============================================
echo    🔥 DEPLOY LOBE CHAT - FIREBASE HOSTING
echo ===============================================
echo.

echo 📋 VERIFICANDO PRE-REQUISITOS...
echo.

:: Verificar se Node.js está instalado
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js nao encontrado!
    echo    Instale em: https://nodejs.org
    pause
    exit /b 1
)
echo ✅ Node.js encontrado

:: Verificar se Firebase CLI está instalado
firebase --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Firebase CLI nao encontrado!
    echo.
    echo 🔧 INSTALANDO FIREBASE CLI...
    npm install -g firebase-tools
    if errorlevel 1 (
        echo ❌ Erro ao instalar Firebase CLI
        pause
        exit /b 1
    )
)
echo ✅ Firebase CLI encontrado

:: Verificar se está no diretório correto
if not exist "lobe-chat" (
    echo ❌ Diretorio lobe-chat nao encontrado!
    echo    Execute este script na pasta que contem lobe-chat/
    pause
    exit /b 1
)
echo ✅ Diretorio lobe-chat encontrado

echo.
echo 🚀 INICIANDO PROCESSO DE DEPLOY...
echo.

:: Entrar no diretório do Lobe Chat
cd lobe-chat

echo 📦 INSTALANDO DEPENDENCIAS...
npm install
if errorlevel 1 (
    echo ❌ Erro ao instalar dependencias
    pause
    exit /b 1
)

echo.
echo 🔨 FAZENDO BUILD DO PROJETO...
npm run build
if errorlevel 1 (
    echo ❌ Erro no build do projeto
    pause
    exit /b 1
)

echo.
echo 🔐 VERIFICANDO LOGIN NO FIREBASE...
firebase projects:list >nul 2>&1
if errorlevel 1 (
    echo 🔑 Fazendo login no Firebase...
    firebase login
    if errorlevel 1 (
        echo ❌ Erro no login do Firebase
        pause
        exit /b 1
    )
)

echo.
echo 🏗️ CONFIGURANDO FIREBASE HOSTING...
echo.

:: Verificar se já foi inicializado
if not exist "firebase.json" (
    echo 🔧 Inicializando Firebase Hosting...
    echo.
    echo INSTRUCOES:
    echo 1. Selecione "Use an existing project" ou crie um novo
    echo 2. Para "public directory", digite: out
    echo 3. Para "single-page app", digite: Y
    echo 4. Para "GitHub deploys", digite: N
    echo 5. Para "overwrite index.html", digite: N
    echo.
    pause
    firebase init hosting
) else (
    echo ✅ Firebase ja configurado
)

echo.
echo 🚀 FAZENDO DEPLOY...
firebase deploy

if errorlevel 1 (
    echo.
    echo ❌ ERRO NO DEPLOY!
    echo.
    echo 🔧 POSSIVEIS SOLUCOES:
    echo 1. Verifique sua conexao com internet
    echo 2. Confirme se esta logado: firebase login
    echo 3. Verifique se o projeto existe: firebase projects:list
    echo 4. Tente novamente: firebase deploy
    echo.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo    🎉 DEPLOY CONCLUIDO COM SUCESSO!
echo ===============================================
echo.
echo 🌐 Seu Lobe Chat esta online!
echo.
echo 📱 ACESSO MOBILE:
echo    - Abra o navegador no celular
echo    - Digite a URL fornecida acima
echo    - Adicione a pagina na tela inicial
echo.
echo 🔗 PROXIMOS PASSOS:
echo    1. Teste o acesso pela URL fornecida
echo    2. Configure dominio personalizado (opcional)
echo    3. Monitore uso no Firebase Console
echo.
echo 💡 DICA: Salve a URL para acesso futuro!
echo.

pause