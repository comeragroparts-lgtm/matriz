"""
Sistema de Auto-actualización del Ejecutable
Descarga y reemplaza el .exe automáticamente desde GitHub Releases
"""
import sys
import os
import time
import shutil
import subprocess
import requests
from pathlib import Path
import tempfile

# Configuración
GITHUB_OWNER = "comeragroparts-lgtm"
GITHUB_REPO = "matriz"
GITHUB_API = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
EXE_NAME = "Lector de planos.exe"


def get_github_token():
    """Obtener token de GitHub si existe"""
    try:
        config_path = Path(__file__).parent.parent / "config" / "github_config.py"
        if config_path.exists():
            import importlib.util
            spec = importlib.util.spec_from_file_location("github_config", config_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.get_token()
    except:
        pass
    return None


def descargar_nueva_version(url_descarga, destino):
    """Descargar el nuevo .exe con barra de progreso"""
    print(f"\n📥 Descargando nueva versión...")
    print(f"   URL: {url_descarga}")
    
    headers = {}
    token = get_github_token()
    if token:
        headers['Authorization'] = f'token {token}'
    
    response = requests.get(url_descarga, headers=headers, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    
    with open(destino, 'wb') as f:
        if total_size == 0:
            f.write(response.content)
        else:
            downloaded = 0
            chunk_size = 8192
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    percent = (downloaded / total_size) * 100
                    print(f"\r   Progreso: {percent:.1f}% ({downloaded / 1024 / 1024:.1f} MB)", end='')
    
    print("\n✅ Descarga completada")
    return True


def obtener_ultima_version():
    """Obtener información de la última versión en GitHub Releases"""
    print("\n🔍 Verificando última versión en GitHub...")
    
    headers = {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'AGROPARTS-Actualizador'
    }
    
    token = get_github_token()
    if token:
        headers['Authorization'] = f'token {token}'
    
    try:
        response = requests.get(GITHUB_API, headers=headers, timeout=10)
        response.raise_for_status()
        
        release = response.json()
        version = release.get('tag_name', release.get('name', 'unknown'))
        
        # Buscar el .exe en los assets
        for asset in release.get('assets', []):
            if asset['name'] == EXE_NAME:
                return {
                    'version': version,
                    'download_url': asset['browser_download_url'],
                    'size': asset['size'],
                    'published_at': release['published_at']
                }
        
        print(f"❌ No se encontró {EXE_NAME} en el release {version}")
        return None
        
    except Exception as e:
        print(f"❌ Error al obtener versión: {e}")
        return None


def actualizar_exe(exe_actual):
    """Proceso principal de actualización"""
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║          ACTUALIZADOR AUTOMÁTICO - Lector de Planos          ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    
    # Obtener info de nueva versión
    info_nueva = obtener_ultima_version()
    
    if not info_nueva:
        print("\n❌ No se pudo obtener información de la nueva versión")
        input("\nPresione Enter para cerrar...")
        return False
    
    print(f"\n📦 Nueva versión disponible: {info_nueva['version']}")
    print(f"   Tamaño: {info_nueva['size'] / 1024 / 1024:.1f} MB")
    print(f"   Publicada: {info_nueva['published_at']}")
    
    # Crear carpeta temporal
    temp_dir = Path(tempfile.gettempdir()) / "matriz_update"
    temp_dir.mkdir(exist_ok=True)
    nuevo_exe = temp_dir / EXE_NAME
    
    # Descargar nueva versión
    try:
        if not descargar_nueva_version(info_nueva['download_url'], nuevo_exe):
            print("\n❌ Error en la descarga")
            input("\nPresione Enter para cerrar...")
            return False
    except Exception as e:
        print(f"\n❌ Error al descargar: {e}")
        input("\nPresione Enter para cerrar...")
        return False
    
    # Verificar descarga
    if not nuevo_exe.exists() or nuevo_exe.stat().st_size < 1024 * 1024:
        print("\n❌ El archivo descargado no es válido")
        input("\nPresione Enter para cerrar...")
        return False
    
    print(f"\n✅ Archivo descargado correctamente: {nuevo_exe}")
    
    # Crear backup del .exe actual
    exe_actual = Path(exe_actual)
    backup = exe_actual.parent / f"{exe_actual.stem}_backup{exe_actual.suffix}"
    
    print(f"\n💾 Creando backup: {backup.name}")
    try:
        if exe_actual.exists():
            shutil.copy2(exe_actual, backup)
            print("   ✅ Backup creado")
    except Exception as e:
        print(f"   ⚠️ No se pudo crear backup: {e}")
    
    # Reemplazar ejecutable
    print(f"\n🔄 Reemplazando ejecutable...")
    print(f"   De: {nuevo_exe}")
    print(f"   A:  {exe_actual}")
    
    try:
        # Dar tiempo para que el proceso padre termine
        time.sleep(2)
        
        # Intentar reemplazar
        shutil.copy2(nuevo_exe, exe_actual)
        print("   ✅ Ejecutable actualizado correctamente")
        
        # Limpiar temporal
        try:
            nuevo_exe.unlink()
            temp_dir.rmdir()
        except:
            pass
        
        # Reiniciar aplicación
        print("\n🚀 Reiniciando aplicación...")
        time.sleep(1)
        
        subprocess.Popen([str(exe_actual)], cwd=str(exe_actual.parent))
        return True
        
    except Exception as e:
        print(f"\n❌ Error al reemplazar ejecutable: {e}")
        
        # Intentar restaurar backup
        if backup.exists():
            try:
                shutil.copy2(backup, exe_actual)
                print("   ✅ Backup restaurado")
            except:
                print("   ❌ No se pudo restaurar backup")
        
        input("\nPresione Enter para cerrar...")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: actualizar_exe.py <ruta_al_exe_actual>")
        sys.exit(1)
    
    exe_actual = sys.argv[1]
    
    if actualizar_exe(exe_actual):
        print("\n✅ Actualización completada exitosamente")
        sys.exit(0)
    else:
        print("\n❌ La actualización falló")
        sys.exit(1)
