@echo off
chcp 65001 >nul
cd /d "%~dp0\.."
python leer_planos.py %*
echo.
pause
