"""
Sistema de Actualización Automática - Descarga Riopaila
Versión: 1.0.0
"""

import os
import sys
import json
import shutil
import subprocess
import requests
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

# Configuración
GITHUB_RAW_URL = "https://raw.githubusercontent.com/USUARIO/REPO/main/"  # Cambiar por tu repo
GITHUB_API_URL = "https://api.github.com/repos/USUARIO/REPO/contents/"  # Cambiar por tu repo
VERSION_FILE = "version.json"
UPDATE_FOLDER = "actualizaciones"

# Detectar si estamos en desarrollo o ejecutable
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def obtener_version_local():
    """Obtener la versión actual de la aplicación"""
    try:
        version_path = os.path.join(BASE_DIR, VERSION_FILE)
        if os.path.exists(version_path):
            with open(version_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('version', '0.0.0')
    except Exception as e:
        print(f"Error al leer versión local: {e}")
    return "0.0.0"


def obtener_version_remota():
    """Obtener la versión disponible en el servidor"""
    try:
        url = f"{GITHUB_RAW_URL}{VERSION_FILE}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('version', '0.0.0'), data.get('cambios', [])
    except Exception as e:
        print(f"Error al obtener versión remota: {e}")
    return None, []


def comparar_versiones(v1, v2):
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


def descargar_actualizacion(archivos_actualizar):
    """Descargar archivos actualizados desde el servidor"""
    try:
        update_dir = os.path.join(BASE_DIR, UPDATE_FOLDER)
        os.makedirs(update_dir, exist_ok=True)
        
        for archivo in archivos_actualizar:
            url = f"{GITHUB_RAW_URL}{archivo}"
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                archivo_local = os.path.join(update_dir, os.path.basename(archivo))
                
                # Si es binario (imágenes, ejecutables)
                if archivo.endswith(('.png', '.jpg', '.ico', '.exe')):
                    with open(archivo_local, 'wb') as f:
                        f.write(response.content)
                else:
                    with open(archivo_local, 'w', encoding='utf-8') as f:
                        f.write(response.text)
                
                print(f"✓ Descargado: {archivo}")
            else:
                print(f"✗ Error al descargar: {archivo}")
                return False
        
        return True
    except Exception as e:
        print(f"Error en descarga: {e}")
        return False


def aplicar_actualizacion():
    """Aplicar los archivos descargados"""
    try:
        update_dir = os.path.join(BASE_DIR, UPDATE_FOLDER)
        
        if not os.path.exists(update_dir):
            return False
        
        # Crear respaldo
        backup_dir = os.path.join(BASE_DIR, "respaldo_" + obtener_version_local())
        os.makedirs(backup_dir, exist_ok=True)
        
        # Copiar archivos actualizados
        for archivo in os.listdir(update_dir):
            origen = os.path.join(update_dir, archivo)
            destino = os.path.join(BASE_DIR, archivo)
            
            # Hacer respaldo del archivo actual si existe
            if os.path.exists(destino):
                shutil.copy2(destino, os.path.join(backup_dir, archivo))
            
            # Copiar el nuevo archivo
            if os.path.isfile(origen):
                shutil.copy2(origen, destino)
                print(f"✓ Actualizado: {archivo}")
        
        # Limpiar carpeta de actualizaciones
        shutil.rmtree(update_dir)
        
        return True
    except Exception as e:
        print(f"Error al aplicar actualización: {e}")
        return False


def verificar_actualizacion():
    """Verificar si hay actualizaciones disponibles"""
    version_local = obtener_version_local()
    version_remota, cambios = obtener_version_remota()
    
    if version_remota and comparar_versiones(version_local, version_remota):
        return True, version_remota, cambios
    
    return False, version_local, []


def mostrar_dialogo_actualizacion(parent, version_nueva, cambios):
    """Mostrar diálogo de actualización"""
    ventana = tk.Toplevel(parent)
    ventana.title("Actualización Disponible")
    ventana.geometry("500x400")
    ventana.resizable(False, False)
    ventana.configure(bg="#F5F5F5")
    
    # Centrar ventana
    ventana.update_idletasks()
    x = (ventana.winfo_screenwidth() // 2) - (500 // 2)
    y = (ventana.winfo_screenheight() // 2) - (400 // 2)
    ventana.geometry(f"500x400+{x}+{y}")
    
    # Header
    header = tk.Frame(ventana, bg="#1F3864", height=60)
    header.pack(fill="x")
    header.pack_propagate(False)
    
    tk.Label(header, text="🔄 Nueva Actualización Disponible", 
             font=("Segoe UI", 14, "bold"), bg="#1F3864", fg="white"
             ).pack(pady=15)
    
    # Contenido
    contenido = tk.Frame(ventana, bg="#F5F5F5", padx=30, pady=20)
    contenido.pack(fill="both", expand=True)
    
    tk.Label(contenido, text=f"Versión actual: {obtener_version_local()}", 
             font=("Segoe UI", 10), bg="#F5F5F5", fg="#666666"
             ).pack(anchor="w", pady=(0, 5))
    
    tk.Label(contenido, text=f"Nueva versión: {version_nueva}", 
             font=("Segoe UI", 12, "bold"), bg="#F5F5F5", fg="#1F3864"
             ).pack(anchor="w", pady=(0, 15))
    
    tk.Label(contenido, text="Cambios en esta versión:", 
             font=("Segoe UI", 10, "bold"), bg="#F5F5F5", fg="#333333"
             ).pack(anchor="w", pady=(0, 5))
    
    # Lista de cambios
    frame_cambios = tk.Frame(contenido, bg="white", relief="solid", bd=1)
    frame_cambios.pack(fill="both", expand=True, pady=(0, 20))
    
    for cambio in cambios:
        tk.Label(frame_cambios, text=f"• {cambio}", 
                 font=("Segoe UI", 9), bg="white", fg="#333333", anchor="w"
                 ).pack(anchor="w", padx=15, pady=3)
    
    # Botones
    frame_botones = tk.Frame(contenido, bg="#F5F5F5")
    frame_botones.pack(fill="x")
    
    resultado = {"actualizar": False}
    
    def actualizar():
        resultado["actualizar"] = True
        ventana.destroy()
    
    def cancelar():
        ventana.destroy()
    
    tk.Button(frame_botones, text="⬇ Actualizar Ahora", 
              font=("Segoe UI", 10, "bold"), bg="#1F3864", fg="white",
              command=actualizar, cursor="hand2", padx=20, pady=10, relief="flat"
              ).pack(side="right", padx=(5, 0))
    
    tk.Button(frame_botones, text="Más Tarde", 
              font=("Segoe UI", 10), bg="white", fg="#666666",
              command=cancelar, cursor="hand2", padx=20, pady=10, relief="solid", bd=1
              ).pack(side="right")
    
    ventana.transient(parent)
    ventana.grab_set()
    ventana.wait_window()
    
    return resultado["actualizar"]


def actualizar_aplicacion(parent):
    """Proceso completo de actualización"""
    try:
        # Verificar actualización
        hay_actualizacion, version, cambios = verificar_actualizacion()
        
        if not hay_actualizacion:
            messagebox.showinfo("Sin Actualizaciones", 
                              f"Ya tienes la última versión ({version})")
            return False
        
        # Mostrar diálogo
        if not mostrar_dialogo_actualizacion(parent, version, cambios):
            return False
        
        # Descargar actualización
        messagebox.showinfo("Descargando", 
                          "Descargando actualización...\nEsto puede tardar unos segundos.")
        
        # Lista de archivos a actualizar (personalizar según necesidad)
        archivos = [
            "src/interfaz_procesos.py",
            "version.json",
            "requirements.txt"
        ]
        
        if not descargar_actualizacion(archivos):
            messagebox.showerror("Error", "Error al descargar la actualización")
            return False
        
        # Aplicar actualización
        if not aplicar_actualizacion():
            messagebox.showerror("Error", "Error al aplicar la actualización")
            return False
        
        # Éxito
        messagebox.showinfo("Actualización Completa", 
                          f"✓ Actualización a v{version} completada.\n\n"
                          "La aplicación se reiniciará.")
        
        # Reiniciar aplicación
        if getattr(sys, 'frozen', False):
            # Si es ejecutable
            subprocess.Popen([sys.executable])
        else:
            # Si es Python
            subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "main.py")])
        
        parent.destroy()
        sys.exit(0)
        
    except Exception as e:
        messagebox.showerror("Error", f"Error en actualización:\n{e}")
        return False


if __name__ == "__main__":
    # Prueba del módulo
    root = tk.Tk()
    root.withdraw()
    actualizar_aplicacion(root)
