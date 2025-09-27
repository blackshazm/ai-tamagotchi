@echo off
title Tamagotchi IA - Interface Web
color 0A

echo.
echo ========================================
echo    🐾 TAMAGOTCHI IA - INTERFACE WEB 🐾
echo ========================================
echo.
echo Iniciando servidor da interface...
echo.

cd /d "%~dp0"

python server.py 8080

pause