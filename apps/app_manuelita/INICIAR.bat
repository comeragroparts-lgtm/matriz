@echo off
chcp 65001 >nul
title 🏭 Extractor de Datos - Manuelita Automatitación
cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║    🏭 EXTRACTOR DE DATOS - MANUELITA AUTOMATITACIÓN          ║
echo ║                                                              ║
echo ║    Iniciando interfaz gráfica...                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

python interfaz_manuelita_azul_blanco.py

if errorlevel 1 (
    echo.
    echo ❌ Ocurrió un error al ejecutar el extractor
    pause
    exit /b 1
)

pause
