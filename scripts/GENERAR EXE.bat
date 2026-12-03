@echo off
rem ═══════════════════════════════════════════════════════════════════
rem  🏗️  GENERADOR DE EJECUTABLE - Sistema Matriz AGROPARTS
rem ═══════════════════════════════════════════════════════════════════
rem  Genera "Lector de planos.exe" usando PyInstaller
rem  Estructura profesional con src/, apps/, assets/, config/
rem ═══════════════════════════════════════════════════════════════════

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║          GENERADOR DE EJECUTABLE - Sistema Matriz            ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0.."

echo [1/4] Verificando estructura...
if not exist "src\interfaz_matriz.py" (
    echo ERROR: No se encuentra src\interfaz_matriz.py
    pause
    exit /b 1
)

echo [2/4] Configurando PyInstaller...
python -m PyInstaller --noconfirm --onefile --windowed ^
  --name "Lector de planos" ^
  --icon "%~dp0..\assets\images\dddddd.ico" ^
  --paths "%~dp0..\src" ^
  --paths "%~dp0..\apps\app_exiros" ^
  --paths "%~dp0..\apps\app_suplos" ^
  --paths "%~dp0..\apps\app_sidoc" ^
  --paths "%~dp0..\apps\app_riopaila" ^
  --paths "%~dp0..\apps\app_manuelita" ^
  --paths "%~dp0..\config" ^
  --add-data "%~dp0..\assets;assets" ^
  --add-data "%~dp0..\templates;templates" ^
  --add-data "%~dp0..\config;config" ^
  --add-data "%~dp0..\apps;apps" ^
  --hidden-import interfaz_matriz ^
  --hidden-import actualizador_matriz ^
  --hidden-import actualizar_exe ^
  --hidden-import interfaz_planos ^
  --hidden-import interfaz_suplos ^
  --hidden-import interfaz_sidoc ^
  --hidden-import leer_planos ^
  --hidden-import leer_suplos ^
  --hidden-import leer_sidoc ^
  --distpath "%~dp0..\dist" ^
  --workpath "%~dp0..\build" ^
  --specpath "%~dp0..\build" ^
  "%~dp0..\src\interfaz_matriz.py"

if errorlevel 1 (
    echo.
    echo ✗ ERROR al generar el ejecutable
    pause
    exit /b 1
)

echo [3/4] Copiando ejecutable a raíz...
copy /y "dist\Lector de planos.exe" "Lector de planos.exe" >nul

echo [4/4] Limpiando archivos temporales...
rem Los archivos temporales ya están en %TEMP%

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║  ✓ EJECUTABLE GENERADO EXITOSAMENTE                          ║
echo ║                                                               ║
echo ║  Ubicación: Lector de planos.exe                             ║
echo ║  También en: dist\Lector de planos.exe                       ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
pause

