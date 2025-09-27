@echo off
REM Script para verificar e iniciar Lobe Chat com Ollama
echo.
echo ========================================
echo  LOBE CHAT + OLLAMA - INICIALIZACAO
echo ========================================
echo.

REM Verificar se Ollama está rodando
echo [1/4] Verificando Ollama...
curl -s http://localhost:11434 >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama nao esta rodando. Iniciando Ollama...
    start "" ollama serve
    timeout /t 5 >nul
) else (
    echo ✅ Ollama está rodando
)

REM Verificar se Lobe Chat está rodando
echo.
echo [2/4] Verificando Lobe Chat...
curl -s http://localhost:3010 >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Lobe Chat nao esta rodando. Iniciando...
    cd /d "D:\Desktop\tamagochi\lobe-chat"
    start "Lobe Chat" powershell -Command "& '.\run-dev.ps1'"
    timeout /t 10 >nul
) else (
    echo ✅ Lobe Chat está rodando na porta 3010
)

REM Listar modelos disponíveis
echo.
echo [3/4] Modelos Ollama disponíveis:
ollama list | findstr -v "NAME"

REM Abrir navegador
echo.
echo [4/4] Abrindo navegador...
echo ✅ Lobe Chat: http://localhost:3010
echo ✅ Ollama API: http://localhost:11434
echo.
start "" "http://localhost:3010"

echo ========================================
echo  SISTEMA PRONTO PARA USO!
echo ========================================
pause