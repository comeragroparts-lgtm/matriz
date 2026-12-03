# -*- coding: utf-8 -*-
"""
Script para configurar el token de GitHub
Ejecuta este script para configurar el acceso a repositorios privados
"""

import webbrowser
from pathlib import Path

print("=" * 70)
print("CONFIGURACIÓN DE TOKEN DE GITHUB")
print("=" * 70)
print()
print("El actualizador necesita un token para acceder al repositorio privado.")
print()
print("PASOS:")
print("1. Se abrirá tu navegador en GitHub")
print("2. Inicia sesión si no lo estás")
print("3. Click en 'Generate new token (classic)'")
print("4. Dale un nombre: 'AGROPARTS Actualizador'")
print("5. Selecciona: ☑ repo (Full control of private repositories)")
print("6. Click 'Generate token' al final de la página")
print("7. COPIA el token (empieza con 'ghp_')")
print()

input("Presiona ENTER para abrir GitHub en tu navegador...")

# Abrir navegador
url = "https://github.com/settings/tokens/new?description=AGROPARTS%20Actualizador&scopes=repo"
webbrowser.open(url)

print()
print("=" * 70)
print("COPIANDO EL TOKEN")
print("=" * 70)
print()
print("Una vez que hayas generado el token:")
token = input("Pega tu token aquí: ").strip()

if not token:
    print()
    print("❌ No ingresaste ningún token. Cancelando...")
    exit(1)

if not token.startswith("ghp_") and not token.startswith("github_pat_"):
    print()
    print("⚠️  El token no tiene el formato esperado.")
    print("   Debería empezar con 'ghp_' o 'github_pat_'")
    continuar = input("¿Continuar de todos modos? (s/n): ").lower()
    if continuar != 's':
        print("Cancelando...")
        exit(1)

# Guardar en github_config.py
config_file = Path(__file__).parent / "github_config.py"

contenido = f'''# -*- coding: utf-8 -*-
"""
Configuración de GitHub para el actualizador
IMPORTANTE: NO compartas este archivo - contiene tu token de acceso
"""

# Token de acceso personal de GitHub
GITHUB_TOKEN = "{token}"

# No modificar estas líneas
def get_token():
    """Obtener el token configurado"""
    return GITHUB_TOKEN

def is_configured():
    """Verificar si hay token configurado"""
    return GITHUB_TOKEN is not None and len(GITHUB_TOKEN) > 0
'''

try:
    with open(config_file, 'w', encoding='utf-8') as f:
        f.write(contenido)
    
    print()
    print("=" * 70)
    print("✅ CONFIGURACIÓN COMPLETA")
    print("=" * 70)
    print()
    print(f"Token guardado en: {config_file}")
    print()
    print("Ahora el actualizador podrá:")
    print("  ✓ Acceder al repositorio privado")
    print("  ✓ Descargar actualizaciones automáticamente")
    print("  ✓ Verificar nuevas versiones")
    print()
    print("🔒 SEGURIDAD:")
    print("  • NO compartas el archivo github_config.py")
    print("  • NO subas este archivo a git")
    print("  • Si expones el token, regenera uno nuevo en GitHub")
    print()
    print("¡Listo! Ahora prueba el actualizador en la interfaz matriz.")
    print()
    
except Exception as e:
    print()
    print(f"❌ Error al guardar configuración: {e}")
    exit(1)
