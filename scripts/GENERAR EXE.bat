@echo off
rem ═══════════════════════════════════════════════════════════════════
rem  🏗️  GENERADOR DE EJECUTABLE - Sistema Matriz AGROPARTS
rem ═══════════════════════════════════════════════════════════════════
rem  Genera carpeta "Lector de planos/" con ejecutable optimizado
rem  Versión ONEDIR: Abre en 2-3 segundos (rápido)
rem ═══════════════════════════════════════════════════════════════════

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║          GENERADOR DE EJECUTABLE - Sistema Matriz            ║
echo ║                   Version Optimizada (Rapida)                 ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0.."

echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python no esta instalado
    pause
    exit /b 1
)
echo      ✅ Python encontrado

echo [2/5] Verificando estructura del proyecto...
if not exist "src\interfaz_matriz.py" (
    echo ❌ ERROR: No se encuentra src\interfaz_matriz.py
    pause
    exit /b 1
)
echo      ✅ Estructura correcta

echo [3/5] Limpiando builds anteriores...
if exist "dist\Lector de planos" (
    rmdir /S /Q "dist\Lector de planos" 2>nul
)
if exist "build\Lector de planos" (
    rmdir /S /Q "build\Lector de planos" 2>nul
)
echo      ✅ Limpieza completada

echo [4/5] Generando ejecutable (esto tarda 2-3 minutos)...
echo.

python -m PyInstaller --noconfirm --onedir --windowed ^
  --name "Lector de planos" ^
  --icon "%~dp0..\assets\images\dddddd.ico" ^
  --add-data "%~dp0..\assets;assets" ^
  --add-data "%~dp0..\templates;templates" ^
  --add-data "%~dp0..\config;config" ^
  --add-data "%~dp0..\apps;apps" ^
  --add-data "%~dp0..\src;src" ^
  --hidden-import apps.app_exiros.interfaz_planos ^
  --hidden-import apps.app_suplos.interfaz_suplos ^
  --hidden-import apps.app_sidoc.interfaz_sidoc ^
  --hidden-import apps.app_exiros.leer_planos ^
  --hidden-import apps.app_suplos.leer_suplos ^
  --hidden-import apps.app_sidoc.leer_sidoc ^
  --hidden-import actualizador_matriz ^
  --hidden-import actualizar_exe ^
  --paths "%~dp0.." ^
  --distpath "%~dp0..\dist" ^
  --workpath "%~dp0..\build" ^
  --specpath "%~dp0..\build" ^
  "%~dp0..\src\interfaz_matriz.py"

if errorlevel 1 (
    echo.
    echo ❌ ERROR al generar el ejecutable
    echo    Revisa los mensajes de error arriba
    pause
    exit /b 1
)

echo.
echo [5/5] Creando acceso directo...
powershell -Command "$WS = New-Object -ComObject WScript.Shell; $SC = $WS.CreateShortcut('%~dp0..\Lector de Planos.lnk'); $SC.TargetPath = '%~dp0..\dist\Lector de planos\Lector de planos.exe'; $SC.WorkingDirectory = '%~dp0..\dist\Lector de planos'; $SC.IconLocation = '%~dp0..\assets\images\dddddd.ico'; $SC.Description = 'Sistema Matriz AGROPARTS'; $SC.Save()"

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║  ✅ EJECUTABLE GENERADO EXITOSAMENTE                          ║
echo ║                                                               ║
echo ║  📂 Ubicación: dist\Lector de planos\                        ║
echo ║  🔗 Acceso directo: Lector de Planos.lnk (en raíz)           ║
echo ║  ⚡ Tiempo de apertura: 2-3 segundos                          ║
echo ║                                                               ║
echo ║  🚀 Para ejecutar:                                            ║
echo ║     Doble click en "Lector de Planos.lnk"                   ║
echo ║     o ejecuta: dist\Lector de planos\Lector de planos.exe   ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
pause
