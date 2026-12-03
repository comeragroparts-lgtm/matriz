@echo off
title Extractor Manuelita
color 0A

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║    🏭 EXTRACTOR DE DATOS - MANUELITA AUTOMATITACIÓN          ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo Elija una opcion:
echo.
echo 1. Interfaz Grafica Simple
echo 2. Modo Consola
echo 3. Ejecutar Directo (sin interfaz)
echo 4. Salir
echo.

set /p opcion="Seleccione una opcion (1-4): "

if "%opcion%"=="1" goto interfaz
if "%opcion%"=="2" goto consola
if "%opcion%"=="3" goto directo
if "%opcion%"=="4" goto salir
goto error

:interfaz
echo.
echo 🖥️  Iniciando interfaz grafica...
python interfaz_manuelita_azul_blanco.py
goto fin

:consola
echo.
echo 💻 Iniciando modo consola...
python extraer_consola.py
goto fin

:directo
echo.
echo 🚀 Ejecutando extractor directo...
python extractor_deepseek_api.py
goto fin

:error
echo.
echo ❌ Opcion no valida
pause
goto inicio

:salir
echo.
echo 👋 Adios!
exit /b 0

:fin
echo.
echo ✅ Proceso completado
pause
