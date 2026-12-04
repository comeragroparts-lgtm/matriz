"""
Sistema de Actualización Centralizado - Interfaz Matriz
Actualiza todo el ecosistema: Matriz + EXIROS + SUPLOS + SIDOC + RIOPAILA + MANUELITA
Versión: 1.2.0
"""

import os
import sys
import json
import shutil
import subprocess
import requests
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

# Importar configuración de GitHub desde config/
sys.path.insert(0, str(Path(__file__).parent.parent / "config"))
try:
    from github_config import get_token, is_configured
    GITHUB_TOKEN = get_token()
    if is_configured():
        print("[TOKEN] Configurado - Acceso a repositorio privado habilitado")
except ImportError:
    GITHUB_TOKEN = None
    print("[ADVERTENCIA] No se encontró github_config.py - Solo funcionará con repositorios públicos")

# Configuración
GITHUB_OWNER = "comeragroparts-lgtm"
GITHUB_REPO = "matriz"
GITHUB_BRANCH = "main"
GITHUB_API_URL = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/contents/"
GITHUB_RAW_URL = f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/{GITHUB_BRANCH}/"
VERSION_FILE = "version_matriz.json"

# Headers para requests
def _get_headers():
    """Obtener headers con token si está configurado"""
    headers = {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'AGROPARTS-Actualizador'
    }
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'
    return headers

def _download_file_content(archivo_path, is_binary=False):
    """
    Descargar contenido de un archivo usando GitHub API o raw
    Funciona con repositorios privados (con token) y públicos
    """
    try:
        # OPCIÓN 1: Intentar con API (funciona con token correcto)
        if GITHUB_TOKEN:
            api_url = f"{GITHUB_API_URL}{archivo_path}"
            print(f"   [*] Intentando API: {api_url[:80]}...")
            
            response = requests.get(api_url, headers=_get_headers(), timeout=10)
            
            if response.status_code == 200:
                import base64
                data = response.json()
                decoded_content = base64.b64decode(data['content'])
                
                if is_binary:
                    return decoded_content, 200
                else:
                    return decoded_content.decode('utf-8'), 200
            else:
                print(f"   [!] API retornó {response.status_code}: {response.json().get('message', '')}")
        
        # OPCIÓN 2: Intentar con raw.githubusercontent (funciona con repos públicos)
        raw_url = f"{GITHUB_RAW_URL}{archivo_path}"
        print(f"   [*] Intentando RAW: {raw_url[:80]}...")
        
        headers = _get_headers() if GITHUB_TOKEN else {}
        response = requests.get(raw_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            if is_binary:
                return response.content, 200
            else:
                return response.text, 200
        else:
            print(f"   [!] RAW retornó {response.status_code}")
            return None, response.status_code
            
    except Exception as e:
        import traceback
        print(f"   [X] Error en descarga: {e}")
        traceback.print_exc()
        return None, 500

# Estructura del proyecto
# BASE_DIR debe apuntar a la raíz del proyecto
if getattr(sys, "frozen", False):
    # Ejecutable: carpeta del .exe
    BASE_DIR = Path(sys.executable).parent.resolve()
else:
    # Desarrollo: estamos en src/, subir un nivel
    BASE_DIR = Path(__file__).parent.parent.resolve()

MODULOS = {
    "matriz": {
        "nombre": "Interfaz Matriz",
        "path": BASE_DIR / "src",
        "archivos": [
            "src/interfaz_matriz.py",
            "config/version_matriz.json"
        ],
        "icono": "🏢",
        "color": "#002A66"
    },
    "exiros": {
        "nombre": "EXIROS",
        "path": BASE_DIR / "apps" / "app_exiros",
        "archivos": [
            "apps/app_exiros/interfaz_planos.py",
            "apps/app_exiros/leer_planos.py",
            "config/version_exiros.json",
            "templates/Plantilla EXIROS.xlsx",
            "templates/Plantilla solicitud.docx",
            "templates/correos_compradores.json"
        ],
        "icono": "📋",
        "color": "#004B9B"
    },
    "suplos": {
        "nombre": "SUPLOS",
        "path": BASE_DIR / "apps" / "app_suplos",
        "archivos": [
            "apps/app_suplos/interfaz_suplos.py",
            "apps/app_suplos/leer_suplos.py",
            "config/version_suplos.json"
        ],
        "icono": "🌱",
        "color": "#006837"
    },
    "sidoc": {
        "nombre": "SIDOC",
        "path": BASE_DIR / "apps" / "app_sidoc",
        "archivos": [
            "apps/app_sidoc/interfaz_sidoc.py",
            "apps/app_sidoc/leer_sidoc.py",
            "config/version_sidoc.json"
        ],
        "icono": "[PKG]",
        "color": "#B84308"
    },
    "riopaila": {
        "nombre": "RIOPAILA",
        "path": BASE_DIR / "apps" / "app_riopaila",
        "archivos": [
            "apps/app_riopaila/main.py",
            "apps/app_riopaila/interfaz_procesos.py",
            "apps/app_riopaila/version.json"
        ],
        "icono": "🍬",
        "color": "#6B21A8"
    },
    "manuelita": {
        "nombre": "MANUELITA",
        "path": BASE_DIR / "apps" / "app_manuelita",
        "archivos": [
            "apps/app_manuelita/interfaz_manuelita_azul_blanco.py",
            "apps/app_manuelita/version.json"
        ],
        "icono": "🌾",
        "color": "#0F766E"
    }
}


class ActualizadorMatriz:
    def __init__(self):
        self.versiones_locales = {}
        self.versiones_remotas = {}
        self.actualizaciones_disponibles = []
        
    def obtener_version_local(self, modulo):
        """Obtener versión local de un módulo"""
        try:
            # Buscar archivo de versión en la carpeta del módulo
            modulo_info = MODULOS[modulo]
            version_file = None
            
            # Buscar el archivo version.json en los archivos del módulo
            for archivo in modulo_info["archivos"]:
                if "version" in archivo.lower() and archivo.endswith(".json"):
                    version_file = BASE_DIR / archivo
                    break
            
            if version_file and version_file.exists():
                with open(version_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('version', '0.0.0'), data.get('fecha', 'Desconocida')
        except Exception as e:
            print(f"Error al leer versión de {modulo}: {e}")
        
        return "0.0.0", "Desconocida"
    
    def obtener_version_remota(self, modulo):
        """Obtener versión remota de un módulo"""
        try:
            # Buscar archivo de versión remoto
            modulo_info = MODULOS[modulo]
            version_file = None
            
            for archivo in modulo_info["archivos"]:
                if "version" in archivo.lower() and archivo.endswith(".json"):
                    version_file = archivo
                    break
            
            if version_file:
                print(f"   [WEB] Descargando: {version_file}")
                print(f"   [WEB] URL API: {GITHUB_API_URL}{version_file}")
                print(f"   [WEB] URL RAW: {GITHUB_RAW_URL}{version_file}")
                content, status_code = _download_file_content(version_file)
                
                print(f"   [NET] Status: {status_code}")
                print(f"   [NET] Content length: {len(content) if content else 0}")
                
                if status_code == 200 and content:
                    import json
                    try:
                        data = json.loads(content)
                        print(f"   [OK] JSON parseado: version={data.get('version')}")
                        return (
                            data.get('version', '0.0.0'),
                            data.get('fecha', 'Desconocida'),
                            data.get('cambios', [])
                        )
                    except json.JSONDecodeError as e:
                        print(f"   [X] Error al parsear JSON: {e}")
                        print(f"   [X] Content: {content[:200]}")
                else:
                    print(f"   [X] Error HTTP {status_code}")
                    if status_code == 404:
                        print(f"   [i] Archivo no encontrado o sin permisos")
                    elif status_code == 403:
                        print(f"   [i] Acceso denegado - verifica token de GitHub")
        except Exception as e:
            print(f"   [X] Excepción: {type(e).__name__}: {e}")
        
        return None, None, []
    
    def comparar_versiones(self, v1, v2):
        """Comparar dos versiones (formato: X.Y.Z)"""
        try:
            v1_parts = [int(x) for x in v1.split('.')]
            v2_parts = [int(x) for x in v2.split('.')]
            
            for i in range(3):
                if v2_parts[i] > v1_parts[i]:
                    return True  # v2 es mayor
                elif v2_parts[i] < v1_parts[i]:
                    return False
            return False  # Son iguales
        except:
            return False
    
    def obtener_version_ejecutable_remota(self):
        """Obtener versión del ejecutable desde GitHub Releases"""
        try:
            releases_url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
            response = requests.get(releases_url, headers=_get_headers(), timeout=10)
            
            if response.status_code == 200:
                release = response.json()
                version = release.get('tag_name', release.get('name', 'unknown'))
                
                # Buscar el .exe en los assets
                for asset in release.get('assets', []):
                    if asset['name'] == "Lector de planos.exe":
                        return {
                            'version': version.replace('v', ''),
                            'download_url': asset['browser_download_url'],
                            'size': asset['size'],
                            'published_at': release.get('published_at', 'Desconocida')
                        }
                
                print(f"   [!] No se encontró ejecutable en release {version}")
                return None
        except Exception as e:
            print(f"   [X] Error al obtener info de release: {e}")
            return None
    
    def verificar_actualizaciones(self):
        """Verificar actualizaciones para todos los módulos"""
        self.actualizaciones_disponibles = []
        self.actualizacion_exe_disponible = None
        
        print("\n" + "=" * 70)
        print("[*] VERIFICANDO ACTUALIZACIONES")
        print("=" * 70)
        
        # Si estamos en modo ejecutable, verificar actualización del .exe
        if getattr(sys, "frozen", False):
            print("\n[EXE] Verificando actualización del ejecutable...")
            info_exe = self.obtener_version_ejecutable_remota()
            
            if info_exe:
                v_local_matriz = self.obtener_version_local("matriz")[0]
                v_remota_exe = info_exe['version']
                
                print(f"   Local (Matriz):  v{v_local_matriz}")
                print(f"   Remota (Release): v{v_remota_exe}")
                
                if self.comparar_versiones(v_local_matriz, v_remota_exe):
                    print(f"   ✨ ACTUALIZACIÓN DEL EJECUTABLE DISPONIBLE")
                    self.actualizacion_exe_disponible = info_exe
                else:
                    print(f"   [OK] Ejecutable actualizado")
            else:
                print(f"   [!] No se pudo verificar versión del ejecutable")
        
        for modulo_id, modulo_info in MODULOS.items():
            print(f"\n[PKG] Módulo: {modulo_info['nombre']}")
            
            # Obtener versiones
            v_local, fecha_local = self.obtener_version_local(modulo_id)
            print(f"   Local:  v{v_local} (Fecha: {fecha_local})")
            
            v_remota, fecha_remota, cambios = self.obtener_version_remota(modulo_id)
            if v_remota:
                print(f"   Remota: v{v_remota} (Fecha: {fecha_remota})")
            else:
                print(f"   [!]  No se pudo obtener versión remota")
            
            self.versiones_locales[modulo_id] = {
                "version": v_local,
                "fecha": fecha_local
            }
            
            if v_remota:
                self.versiones_remotas[modulo_id] = {
                    "version": v_remota,
                    "fecha": fecha_remota,
                    "cambios": cambios
                }
                
                # Verificar si hay actualización
                hay_actualizacion = self.comparar_versiones(v_local, v_remota)
                if hay_actualizacion:
                    print(f"   ✨ ACTUALIZACIÓN DISPONIBLE: v{v_local} → v{v_remota}")
                    self.actualizaciones_disponibles.append({
                        "modulo": modulo_id,
                        "nombre": modulo_info["nombre"],
                        "v_actual": v_local,
                        "v_nueva": v_remota,
                        "cambios": cambios,
                        "icono": modulo_info["icono"],
                        "color": modulo_info["color"]
                    })
                else:
                    print(f"   [OK] Versión actualizada")
        
        print("\n" + "=" * 70)
        total_actualizaciones = len(self.actualizaciones_disponibles)
        if self.actualizacion_exe_disponible:
            total_actualizaciones += 1
            print(f"📊 RESUMEN: {total_actualizaciones} actualización(es) disponible(s)")
            print(f"   • {len(self.actualizaciones_disponibles)} módulos")
            print(f"   • 1 ejecutable (.exe)")
        else:
            print(f"📊 RESUMEN: {total_actualizaciones} actualización(es) disponible(s)")
        print("=" * 70 + "\n")
        
        return total_actualizaciones > 0
    
    def descargar_modulo(self, modulo_id, progress_callback=None):
        """Descargar archivos de un módulo"""
        try:
            modulo_info = MODULOS[modulo_id]
            update_dir = BASE_DIR / "actualizaciones" / modulo_id
            update_dir.mkdir(parents=True, exist_ok=True)
            
            total = len(modulo_info["archivos"])
            for i, archivo in enumerate(modulo_info["archivos"]):
                if progress_callback:
                    progress_callback(i + 1, total, f"Descargando {archivo}...")
                
                print(f"[WEB] Descargando: {archivo}")
                
                # Detectar si es binario
                is_binary = archivo.endswith(('.png', '.jpg', '.ico', '.exe', '.dll', '.so', '.xlsx', '.docx', '.xls', '.doc'))
                
                content, status_code = _download_file_content(archivo, is_binary=is_binary)
                
                if status_code == 200 and content is not None:
                    # Mantener estructura de carpetas completa
                    archivo_path = Path(archivo)
                    archivo_local = update_dir / archivo_path
                    
                    # Crear todas las carpetas necesarias
                    archivo_local.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Guardar archivo
                    if is_binary:
                        with open(archivo_local, 'wb') as f:
                            f.write(content)
                    else:
                        with open(archivo_local, 'w', encoding='utf-8') as f:
                            f.write(content)
                    
                    print(f"[OK] Descargado: {archivo} → {archivo_local}")
                else:
                    print(f"✗ Error {status_code} al descargar: {archivo}")
                    if status_code == 404:
                        print(f"[i] Archivo no encontrado: {archivo}")
                    elif status_code == 403:
                        print(f"[i] Acceso denegado. Verifica permisos del token")
                    return False
            
            return True
        except Exception as e:
            import traceback
            print(f"[X] Error en descarga de {modulo_id}:")
            print(traceback.format_exc())
            return False
    
    def aplicar_actualizacion(self, modulo_id):
        """Aplicar actualización de un módulo"""
        try:
            modulo_info = MODULOS[modulo_id]
            update_dir = BASE_DIR / "actualizaciones" / modulo_id
            
            if not update_dir.exists():
                print(f"[X] No existe carpeta de actualización: {update_dir}")
                return False
            
            # Crear respaldo
            version_local = self.versiones_locales[modulo_id]["version"]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = BASE_DIR / f"respaldo_{modulo_id}_{version_local}_{timestamp}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"[PKG] Creando respaldo en: {backup_dir}")
            
            # Aplicar archivos
            for archivo in modulo_info["archivos"]:
                archivo_path = Path(archivo)
                origen = update_dir / archivo_path
                destino = BASE_DIR / archivo_path
                
                print(f"📄 Procesando: {archivo}")
                print(f"   Origen: {origen}")
                print(f"   Destino: {destino}")
                
                if not origen.exists():
                    print(f"[!]  No se encontró archivo descargado: {origen}")
                    continue
                
                # Hacer respaldo del archivo actual
                if destino.exists():
                    backup_file = backup_dir / archivo_path.name
                    shutil.copy2(destino, backup_file)
                    print(f"💾 Respaldo creado: {backup_file}")
                
                # Crear carpetas de destino si no existen
                destino.parent.mkdir(parents=True, exist_ok=True)
                
                # Copiar archivo actualizado
                shutil.copy2(origen, destino)
                print(f"✅ Actualizado: {destino}")
            
            # Limpiar carpeta de actualizaciones
            shutil.rmtree(update_dir)
            print(f"🗑️  Limpieza completada: {update_dir}")
            
            return True
        except Exception as e:
            import traceback
            print(f"[X] Error al aplicar actualización de {modulo_id}:")
            print(traceback.format_exc())
            return False


class VentanaActualizacion(tk.Toplevel):
    def __init__(self, parent, actualizador):
        super().__init__(parent)
        
        self.actualizador = actualizador
        self.modulos_seleccionados = []
        
        self.title("Actualizaciones Disponibles")
        self.geometry("700x600")
        self.resizable(False, False)
        self.configure(bg="#F5F5F5")
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"700x600+{x}+{y}")
        
        self._crear_ui()
        
        self.transient(parent)
        self.grab_set()
    
    def _crear_ui(self):
        # Header con gradiente visual mejorado
        header = tk.Frame(self, bg="#1E3A8A", height=80)  # Azul más intenso
        header.pack(fill="x")
        header.pack_propagate(False)
        
        # Título con emoji más grande
        tk.Label(header, text="✨ Actualizaciones Disponibles", 
                 font=("Segoe UI", 18, "bold"), bg="#1E3A8A", fg="white"
                 ).pack(pady=25)
        
        # Contenido con fondo mejorado
        contenido = tk.Frame(self, bg="#F8FAFC", padx=30, pady=20)  # Fondo más claro
        contenido.pack(fill="both", expand=True)
        
        # Subtítulo con estilo mejorado
        tk.Label(contenido, text="💡 Selecciona lo que deseas actualizar:", 
                 font=("Segoe UI", 12, "bold"), bg="#F8FAFC", fg="#1E293B"
                 ).pack(anchor="w", pady=(0, 15))
        
        # Frame con scroll para módulos - diseño mejorado
        canvas_frame = tk.Frame(contenido, bg="white", relief="flat", bd=0)
        canvas_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Agregar sombra visual con borde
        shadow_frame = tk.Frame(canvas_frame, bg="#CBD5E1", bd=0)
        shadow_frame.pack(fill="both", expand=True, padx=1, pady=1)
        
        canvas = tk.Canvas(shadow_frame, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(shadow_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Listar actualizaciones
        self.checkboxes = {}
        
        # Si hay actualización de ejecutable, mostrarla primero
        if self.actualizador.actualizacion_exe_disponible:
            self._crear_tarjeta_ejecutable(scrollable_frame, self.actualizador.actualizacion_exe_disponible)
        
        for actualizacion in self.actualizador.actualizaciones_disponibles:
            self._crear_tarjeta_modulo(scrollable_frame, actualizacion)
        
        # Botones con diseño moderno
        frame_botones = tk.Frame(contenido, bg="#F8FAFC")
        frame_botones.pack(fill="x")
        
        # Botón Cancelar con hover effect
        btn_cancelar = tk.Button(
            frame_botones, text="✖ Cancelar", 
            font=("Segoe UI", 10, "bold"), bg="#F1F5F9", fg="#64748B",
            command=self.destroy, cursor="hand2", padx=20, pady=10, 
            relief="flat", bd=0, activebackground="#E2E8F0"
        )
        btn_cancelar.pack(side="right", padx=(10, 0))
        
        # Botón Actualizar con color VERDE MODERNO para validar cambios
        self.btn_actualizar = tk.Button(
            frame_botones, text="⚡ Actualizar Seleccionados", 
            font=("Segoe UI", 11, "bold"), bg="#10B981", fg="white",  # VERDE ESMERALDA
            command=self.iniciar_actualizacion, cursor="hand2", 
            padx=25, pady=12, relief="flat", bd=0, 
            activebackground="#059669"  # Verde más oscuro al hacer clic
        )
        self.btn_actualizar.pack(side="right")
    
    def _crear_tarjeta_ejecutable(self, parent, info_exe):
        """Crear tarjeta especial para actualización del ejecutable - DISEÑO MEJORADO"""
        frame = tk.Frame(parent, bg="white", relief="flat", bd=0)
        frame.pack(fill="x", padx=10, pady=10)
        
        # Borde con color degradado
        border_frame = tk.Frame(frame, bg="#FB923C", bd=0)  # Naranja más vibrante
        border_frame.pack(fill="both", expand=True)
        
        inner_frame = tk.Frame(border_frame, bg="white")
        inner_frame.pack(fill="both", expand=True, padx=3, pady=3)
        
        # Header con gradiente visual
        header_frame = tk.Frame(inner_frame, bg="#F97316")  # Naranja brillante
        header_frame.pack(fill="x")
        
        header_content = tk.Frame(header_frame, bg="#F97316")
        header_content.pack(fill="x", padx=20, pady=15)
        
        tk.Label(
            header_content, text="⚡", 
            font=("Segoe UI", 28), bg="#F97316", fg="white"
        ).pack(side="left", padx=(0, 10))
        
        tk.Label(
            header_content, 
            text="ACTUALIZACIÓN DEL SISTEMA COMPLETO", 
            font=("Segoe UI", 13, "bold"), bg="#F97316", fg="white"
        ).pack(side="left")
        
        # Versiones con diseño moderno
        info_frame = tk.Frame(inner_frame, bg="#FFF7ED", padx=20, pady=15)
        info_frame.pack(fill="x")
        
        v_local = self.actualizador.versiones_locales["matriz"]["version"]
        v_remota = info_exe['version']
        
        # Versión actual y nueva en una fila
        version_row = tk.Frame(info_frame, bg="#FFF7ED")
        version_row.pack(fill="x", pady=(0, 10))
        
        tk.Label(
            version_row, 
            text=f"📦 Nueva versión disponible:", 
            font=("Segoe UI", 11, "bold"), bg="#FFF7ED", fg="#C2410C"
        ).pack(side="left")
        
        tk.Label(
            version_row, 
            text=f"  v{v_local}", 
            font=("Segoe UI", 11), bg="#FFF7ED", fg="#78350F"
        ).pack(side="left")
        
        tk.Label(
            version_row, 
            text=" → ", 
            font=("Segoe UI", 14, "bold"), bg="#FFF7ED", fg="#EA580C"
        ).pack(side="left")
        
        tk.Label(
            version_row, 
            text=f"v{v_remota}", 
            font=("Segoe UI", 11, "bold"), bg="#FFF7ED", fg="#C2410C"
        ).pack(side="left")
        
        # Info adicional
        tk.Label(
            info_frame, 
            text=f"💾 Tamaño: {info_exe['size'] / 1024 / 1024:.1f} MB  •  📅 Publicado: {info_exe['published_at'][:10]}", 
            font=("Segoe UI", 9), bg="#FFF7ED", fg="#78350F"
        ).pack(anchor="w")
        
        # Botón de actualización con diseño destacado
        btn_frame = tk.Frame(inner_frame, bg="white", padx=20, pady=15)
        btn_frame.pack(fill="x")
        
        # Advertencia con icono
        warning_frame = tk.Frame(btn_frame, bg="#FEF3C7", bd=0)
        warning_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(
            warning_frame, 
            text="⚠️  Esto cerrará y reiniciará la aplicación automáticamente", 
            font=("Segoe UI", 9, "italic"), bg="#FEF3C7", fg="#92400E",
            padx=10, pady=8
        ).pack()
        
        # Botón grande y llamativo - COLOR MORADO para validar
        tk.Button(
            btn_frame, text="⚡ Actualizar Sistema Completo Ahora", 
            font=("Segoe UI", 12, "bold"), bg="#8B5CF6", fg="white",  # MORADO VIBRANTE
            command=self.actualizar_ejecutable, cursor="hand2", 
            padx=30, pady=15, relief="flat", bd=0,
            activebackground="#7C3AED"  # Morado más oscuro al hacer clic
        ).pack()
    
    def _crear_tarjeta_modulo(self, parent, act):
        frame = tk.Frame(parent, bg="white", relief="solid", bd=1)
        frame.pack(fill="x", padx=10, pady=5)
        
        # Checkbox y header
        header_frame = tk.Frame(frame, bg=act["color"])
        header_frame.pack(fill="x")
        
        var = tk.BooleanVar(value=True)
        self.checkboxes[act["modulo"]] = var
        
        cb = tk.Checkbutton(
            header_frame, variable=var, bg=act["color"], 
            activebackground=act["color"], selectcolor=act["color"]
        )
        cb.pack(side="left", padx=10, pady=8)
        
        tk.Label(
            header_frame, text=f"{act['icono']} {act['nombre']}", 
            font=("Segoe UI", 11, "bold"), bg=act["color"], fg="white"
        ).pack(side="left", pady=8)
        
        # Versiones
        info_frame = tk.Frame(frame, bg="white", padx=15, pady=10)
        info_frame.pack(fill="x")
        
        tk.Label(
            info_frame, text=f"Versión actual: {act['v_actual']}  →  Nueva: {act['v_nueva']}", 
            font=("Segoe UI", 9), bg="white", fg="#666666"
        ).pack(anchor="w")
        
        # Cambios
        if act["cambios"]:
            tk.Label(
                info_frame, text="Cambios:", 
                font=("Segoe UI", 9, "bold"), bg="white", fg="#333333"
            ).pack(anchor="w", pady=(5, 2))
            
            for cambio in act["cambios"][:3]:  # Mostrar solo 3 primeros
                tk.Label(
                    info_frame, text=f"  • {cambio}", 
                    font=("Segoe UI", 8), bg="white", fg="#555555"
                ).pack(anchor="w")
    
    def actualizar_ejecutable(self):
        """Lanzar el actualizador del ejecutable"""
        if not self.actualizador.actualizacion_exe_disponible:
            messagebox.showerror("Error", "No hay información de actualización del ejecutable")
            return
        
        respuesta = messagebox.askyesno(
            "Confirmar Actualización del Sistema",
            "⚡ Se descargará y reemplazará el ejecutable completo.\n\n"
            "El proceso:\n"
            "1. Descargará la nueva versión desde GitHub\n"
            "2. Creará un backup del ejecutable actual\n"
            "3. Reemplazará el ejecutable\n"
            "4. Reiniciará la aplicación\n\n"
            "⚠️ La aplicación se cerrará durante este proceso.\n\n"
            "¿Deseas continuar?",
            icon="warning"
        )
        
        if not respuesta:
            return
        
        try:
            # Obtener ruta del actualizador
            if getattr(sys, "frozen", False):
                # Estamos en ejecutable
                exe_actual = sys.executable
                
                # El script actualizar_exe.py debe estar en _internal o como recurso
                # Lo vamos a extraer del ejecutable si está empaquetado
                script_path = Path(sys._MEIPASS) / "src" / "actualizar_exe.py"
                
                if not script_path.exists():
                    messagebox.showerror(
                        "Error", 
                        "No se encontró el script de actualización.\n"
                        "Verifica que actualizar_exe.py esté incluido en el ejecutable."
                    )
                    return
                
                # Lanzar actualizador como proceso separado
                print(f"\n[EXE] Lanzando actualizador...")
                print(f"   Script: {script_path}")
                print(f"   Ejecutable: {exe_actual}")
                
                # Usar pythonw para no mostrar consola
                subprocess.Popen(
                    [sys.executable, str(script_path), exe_actual],
                    creationflags=subprocess.CREATE_NEW_CONSOLE
                )
                
                # Cerrar aplicación actual
                print(f"[EXE] Cerrando aplicación para permitir actualización...")
                self.destroy()
                sys.exit(0)
            else:
                messagebox.showinfo(
                    "Modo Desarrollo",
                    "La actualización automática del ejecutable solo funciona\n"
                    "cuando la aplicación está empaquetada como .exe\n\n"
                    "En modo desarrollo, usa GENERAR EXE.bat manualmente."
                )
        
        except Exception as e:
            import traceback
            print(f"[X] Error al lanzar actualizador del ejecutable:")
            print(traceback.format_exc())
            messagebox.showerror(
                "Error", 
                f"No se pudo iniciar la actualización del ejecutable:\n{e}"
            )
    
    def iniciar_actualizacion(self):
        # Obtener módulos seleccionados
        self.modulos_seleccionados = [
            modulo for modulo, var in self.checkboxes.items() if var.get()
        ]
        
        if not self.modulos_seleccionados:
            messagebox.showwarning("Sin Selección", "Selecciona al menos un módulo para actualizar")
            return
        
        # Crear ventana de progreso - DISEÑO MEJORADO
        self.ventana_progreso = tk.Toplevel(self)
        self.ventana_progreso.title("🔄 Actualizando Sistema")
        self.ventana_progreso.geometry("550x350")
        self.ventana_progreso.resizable(False, False)
        self.ventana_progreso.configure(bg="#F8FAFC")
        
        # Centrar
        self.ventana_progreso.update_idletasks()
        x = (self.ventana_progreso.winfo_screenwidth() // 2) - (550 // 2)
        y = (self.ventana_progreso.winfo_screenheight() // 2) - (350 // 2)
        self.ventana_progreso.geometry(f"550x350+{x}+{y}")
        
        # Header con color
        header = tk.Frame(self.ventana_progreso, bg="#10B981", height=60)  # Verde esmeralda
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header, text="⚡ Actualizando Sistema", 
            font=("Segoe UI", 16, "bold"), bg="#10B981", fg="white"
        ).pack(pady=15)
        
        # Contenido
        content = tk.Frame(self.ventana_progreso, bg="#F8FAFC")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Icono animado grande
        tk.Label(
            content, text="🔄", 
            font=("Segoe UI", 48), bg="#F8FAFC"
        ).pack(pady=(0, 20))
        
        # Label de estado
        self.progreso_label = tk.Label(
            content, text="Preparando actualización...", 
            font=("Segoe UI", 11, "bold"), bg="#F8FAFC", fg="#1E293B"
        )
        self.progreso_label.pack(pady=10)
        
        # Barra de progreso moderna
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("green.Horizontal.TProgressbar", 
                       troughcolor='#E2E8F0',
                       background='#10B981',  # Verde esmeralda
                       bordercolor='#E2E8F0',
                       lightcolor='#10B981',
                       darkcolor='#059669')
        
        self.progreso_bar = ttk.Progressbar(
            content, length=450, mode='determinate',
            style="green.Horizontal.TProgressbar"
        )
        self.progreso_bar.pack(pady=20)
        
        # Porcentaje
        self.porcentaje_label = tk.Label(
            content, text="0%", 
            font=("Segoe UI", 10), bg="#F8FAFC", fg="#64748B"
        )
        self.porcentaje_label.pack()
        
        self.ventana_progreso.transient(self)
        self.ventana_progreso.grab_set()
        
        # Iniciar actualización en thread
        import threading
        threading.Thread(target=self._proceso_actualizacion, daemon=True).start()
    
    def _proceso_actualizacion(self):
        total_modulos = len(self.modulos_seleccionados)
        exito = True
        modulos_actualizados = []
        
        print("\n" + "=" * 70)
        print("🚀 INICIANDO PROCESO DE ACTUALIZACIÓN")
        print("=" * 70)
        
        for i, modulo in enumerate(self.modulos_seleccionados):
            print(f"\n[PKG] [{i+1}/{total_modulos}] Procesando: {MODULOS[modulo]['nombre']}")
            
            porcentaje = int((i / total_modulos) * 100)
            self.progreso_label.config(text=f"Actualizando {MODULOS[modulo]['nombre']}...")
            self.progreso_bar['value'] = porcentaje
            self.porcentaje_label.config(text=f"{porcentaje}%")
            
            # Obtener versiones
            v_actual = self.actualizador.versiones_locales[modulo]["version"]
            v_nueva = self.actualizador.versiones_remotas[modulo]["version"]
            print(f"   v{v_actual} → v{v_nueva}")
            
            # Descargar
            print(f"   [DOWN] Descargando archivos...")
            if not self.actualizador.descargar_modulo(modulo):
                print(f"   [X] Error en descarga de {modulo}")
                exito = False
                break
            print(f"   ✅ Descarga completada")
            
            # Aplicar
            print(f"   [TOOL] Aplicando actualización...")
            if not self.actualizador.aplicar_actualizacion(modulo):
                print(f"   [X] Error al aplicar actualización de {modulo}")
                exito = False
                break
            print(f"   ✅ Actualización aplicada")
            
            # Guardar info de actualización exitosa
            modulos_actualizados.append({
                "nombre": MODULOS[modulo]["nombre"],
                "icono": MODULOS[modulo]["icono"],
                "v_actual": v_actual,
                "v_nueva": v_nueva
            })
        
        self.progreso_bar['value'] = 100
        self.porcentaje_label.config(text="100%")
        self.progreso_label.config(text="✅ Actualización completada!")
        self.ventana_progreso.after(500, self.ventana_progreso.destroy)
        
        print("\n" + "=" * 70)
        if exito and modulos_actualizados:
            print(f"✅ ACTUALIZACIÓN COMPLETA - {len(modulos_actualizados)} módulo(s)")
            # Crear mensaje detallado con versiones
            mensaje = f"✅ Se actualizaron {total_modulos} módulo(s) correctamente:\n\n"
            for mod in modulos_actualizados:
                mensaje += f"{mod['icono']} {mod['nombre']}: v{mod['v_actual']} → v{mod['v_nueva']}\n"
                print(f"   {mod['icono']} {mod['nombre']}: v{mod['v_actual']} → v{mod['v_nueva']}")
            mensaje += "\n[i] Se recomienda reiniciar la aplicación para aplicar los cambios."
            
            self.after(600, lambda: messagebox.showinfo(
                "Actualización Completa", 
                mensaje
            ))
            self.after(700, self.destroy)
        else:
            print(f"[X] ERROR EN ACTUALIZACIÓN")
            self.after(600, lambda: messagebox.showerror(
                "Error", 
                "Ocurrió un error durante la actualización.\n"
                "Revisa los respaldos en caso de problemas.\n"
                "Consulta la consola para más detalles."
            ))
        print("=" * 70 + "\n")


def verificar_y_actualizar(parent):
    """Función principal para verificar y actualizar"""
    try:
        actualizador = ActualizadorMatriz()
        
        # Verificar sin mensaje previo
        hay_actualizaciones = actualizador.verificar_actualizaciones()
        
        if not hay_actualizaciones:
            # Crear mensaje con versiones actuales
            mensaje = "✅ Todos los módulos están actualizados\n\nVersiones actuales:\n\n"
            for modulo_id, modulo_info in MODULOS.items():
                if modulo_id in actualizador.versiones_locales:
                    version = actualizador.versiones_locales[modulo_id]["version"]
                    mensaje += f"{modulo_info['icono']} {modulo_info['nombre']}: v{version}\n"
            
            messagebox.showinfo(
                "Sin Actualizaciones", 
                mensaje
            )
            return
        
        # Mostrar ventana de actualización
        ventana = VentanaActualizacion(parent, actualizador)
        ventana.wait_window()
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"Error completo:\n{error_detail}")
        messagebox.showerror("Error", f"Error al verificar actualizaciones:\n{e}\n\nVer consola para más detalles.")


if __name__ == "__main__":
    # Prueba del módulo
    root = tk.Tk()
    root.withdraw()
    verificar_y_actualizar(root)
    root.mainloop()

