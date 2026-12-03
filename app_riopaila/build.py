"""
Script de construcción del ejecutable
Genera DescargaRiopaila.exe usando PyInstaller
"""

import os
import subprocess
import shutil
import sys

print("=" * 60)
print("  CONSTRUCCIÓN DE EJECUTABLE - DESCARGA RIOPAILA")
print("=" * 60)
print()

# Verificar que PyInstaller esté instalado
try:
    import PyInstaller
    print("✅ PyInstaller encontrado")
except ImportError:
    print("❌ PyInstaller no encontrado. Instalando...")
    subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
    print("✅ PyInstaller instalado")

print()
print("📦 Configurando construcción...")

# Configuración
APP_NAME = "DescargaRiopaila"
MAIN_SCRIPT = "main.py"
ICON_PATH = os.path.join("assets", "dddddd.ico")

# Comando de PyInstaller
cmd = [
    sys.executable, "-m", "PyInstaller",
    "--name", APP_NAME,
    "--windowed",  # Sin consola
    "--onedir",    # Un directorio con todos los archivos
    "--icon", ICON_PATH,
    
    # Agregar archivos de datos
    "--add-data", f"assets{os.pathsep}assets",
    
    # Ocultar imports
    "--hidden-import", "PIL._tkinter_finder",
    "--hidden-import", "selenium",
    "--hidden-import", "openpyxl",
    "--hidden-import", "bs4",
    
    # Archivo principal
    MAIN_SCRIPT
]

print(f"🔨 Ejecutando PyInstaller...")
print(f"   Comando: {' '.join(cmd)}")
print()

# Ejecutar PyInstaller
result = subprocess.run(cmd)

if result.returncode == 0:
    print()
    print("=" * 60)
    print("✅ CONSTRUCCIÓN EXITOSA")
    print("=" * 60)
    print()
    print(f"📁 Ejecutable generado en: dist/{APP_NAME}/")
    print(f"🚀 Archivo principal: dist/{APP_NAME}/{APP_NAME}.exe")
    print()
    print("📋 Próximos pasos:")
    print("   1. Probar el ejecutable en dist/DescargaRiopaila/")
    print("   2. Copiar la carpeta completa para distribuir")
    print("   3. Asegurarse de tener Chrome y ChromeDriver instalados")
    print()
    
    # Crear carpeta descargas en dist si no existe
    dist_downloads = os.path.join("dist", APP_NAME, "descargas")
    os.makedirs(dist_downloads, exist_ok=True)
    print(f"✅ Carpeta 'descargas' creada en {dist_downloads}")
    
else:
    print()
    print("=" * 60)
    print("❌ ERROR EN LA CONSTRUCCIÓN")
    print("=" * 60)
    print()
    print("Revisa los mensajes de error arriba.")
    print("Asegúrate de que todas las dependencias estén instaladas:")
    print("   pip install -r requirements.txt")
    print()

print("=" * 60)
