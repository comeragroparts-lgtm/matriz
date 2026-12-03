@echo off
rem Vuelve a generar "Lector de planos.exe" (solo se necesita en el PC que tiene Python y PyInstaller)
cd /d "%~dp0"
python -m PyInstaller --noconfirm --onefile --windowed --name "Lector de planos" ^
  --icon "%~dp0multimedia\dddddd.ico" ^
  --paths "%~dp0EXIROS" ^
  --add-data "%~dp0multimedia;multimedia" ^
  --hidden-import interfaz_matriz --hidden-import interfaz_planos --hidden-import interfaz_suplos --hidden-import interfaz_sidoc --hidden-import leer_sidoc ^
  --distpath "%~dp0dist" --workpath "%TEMP%\pyi_build" --specpath "%TEMP%\pyi_build" interfaz_matriz.py
if errorlevel 1 (echo. & echo ERROR al generar el .exe & pause & exit /b 1)
copy /y "dist\Lector de planos.exe" "Lector de planos.exe" >nul
echo.
echo Listo: "Lector de planos.exe"
pause
