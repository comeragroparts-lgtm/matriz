@echo off
rem ═══════════════════════════════════════════════════════════════════
rem  🏗️  CREAR INSTALADOR PROFESIONAL - Sistema Matriz AGROPARTS
rem ═══════════════════════════════════════════════════════════════════
rem  Genera un instalador .exe profesional usando Inno Setup
rem  Requiere tener Inno Setup instalado
rem ═══════════════════════════════════════════════════════════════════

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║      CREAR INSTALADOR PROFESIONAL - Sistema Matriz           ║
echo ║                   Version 1.9.1                               ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo [1/4] Verificando Inno Setup...

rem Buscar Inno Setup en las ubicaciones comunes
set "INNO_PATH="
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "INNO_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "INNO_PATH=C:\Program Files\Inno Setup 6\ISCC.exe"
) else if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
    set "INNO_PATH=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
) else if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" (
    set "INNO_PATH=%ProgramFiles%\Inno Setup 6\ISCC.exe"
)

if "%INNO_PATH%"=="" (
    echo.
    echo ❌ ERROR: Inno Setup no está instalado
    echo.
    echo Para crear el instalador necesitas instalar Inno Setup:
    echo.
    echo 1. Descarga desde: https://jrsoftware.org/isdl.php
    echo 2. Instala Inno Setup 6
    echo 3. Ejecuta este script nuevamente
    echo.
    pause
    exit /b 1
)

echo      ✅ Inno Setup encontrado

echo [2/4] Verificando ejecutable...
if not exist "..\dist\Lector de planos\Lector de planos.exe" (
    echo.
    echo ❌ ERROR: No se encuentra el ejecutable
    echo.
    echo Primero debes generar el .exe con:
    echo    scripts\GENERAR EXE.bat
    echo.
    pause
    exit /b 1
)
echo      ✅ Ejecutable encontrado

echo [3/4] Creando carpeta de salida...
if not exist "output" mkdir "output"
echo      ✅ Carpeta creada

echo [4/4] Compilando instalador (esto tarda 1-2 minutos)...
echo.

"%INNO_PATH%" "setup.iss"

if errorlevel 1 (
    echo.
    echo ❌ ERROR al compilar el instalador
    echo    Revisa los mensajes de error arriba
    pause
    exit /b 1
)

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║  ✅ INSTALADOR CREADO EXITOSAMENTE                            ║
echo ║                                                               ║
echo ║  📦 Ubicación: installer\output\                              ║
echo ║  📁 Nombre: Sistema_Matriz_AGROPARTS_v1.9.1_Setup.exe        ║
echo ║                                                               ║
echo ║  🚀 Para instalar en otro PC:                                 ║
echo ║     1. Copia el instalador al otro PC                        ║
echo ║     2. Ejecuta el instalador como Administrador              ║
echo ║     3. Sigue el asistente de instalación                     ║
echo ║                                                               ║
echo ║  ⚠️  IMPORTANTE:                                              ║
echo ║     - EXIROS, SUPLOS, SIDOC funcionan sin dependencias       ║
echo ║     - RIOPAILA y MANUELITA requieren Python instalado        ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

rem Abrir carpeta de salida
start explorer "output"

pause
