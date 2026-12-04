@echo off
chcp 65001 > nul
echo ============================================
echo DIAGNÓSTICO DEL ACTUALIZADOR
echo ============================================
echo.

cd /d "%~dp0.."

echo [1] Verificando Python...
python --version
echo.

echo [2] Verificando conexión a GitHub...
curl -I -s https://github.com 2>nul | findstr "HTTP"
echo.

echo [3] Intentando descargar version_exiros.json desde GitHub...
curl -s "https://raw.githubusercontent.com/comeragroparts-lgtm/matriz/main/config/version_exiros.json"
echo.
echo.

echo [4] Versión local de EXIROS:
type "config\version_exiros.json"
echo.
echo.

echo [5] Ejecutando verificación de actualizaciones...
python -c "import sys; sys.path.insert(0, 'src'); from actualizador_matriz import ActualizadorMatriz; act = ActualizadorMatriz(); print('Versiones locales:'); [print(f'  {k}: {v}') for k,v in act.versiones_locales.items()]; print('\nVerificando actualizaciones...'); act.verificar_actualizaciones(); print(f'\nActualizaciones encontradas: {len(act.actualizaciones_disponibles)}'); [print(f'  - {a}') for a in act.actualizaciones_disponibles]"
echo.

echo ============================================
echo DIAGNÓSTICO COMPLETADO
echo ============================================
pause
