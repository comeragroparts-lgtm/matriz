"""
Script de diagnóstico - Captura HTML de un proceso de Riopaila para análisis
"""
import os
import sys
import time
import re
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

BASE_URL = "https://rioaliados.avanti-lean.com"
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "descargas")

def crear_driver():
    options = Options()
    options.add_argument("--start-maximized")
    return webdriver.Chrome(options=options)

def login_riopaila(driver, usuario, password):
    """Login en Riopaila"""
    print("🔐 Login en Riopaila...")
    driver.get(f"{BASE_URL}/usuario/proveedor/login")
    time.sleep(2)
    
    driver.find_element(By.ID, "id_identificacion").send_keys(usuario)
    driver.find_element(By.ID, "id_password").send_keys(password)
    driver.find_element(By.ID, "id_password").submit()
    
    time.sleep(5)
    print(f"✓ URL después de login: {driver.current_url}")
    return "login" not in driver.current_url.lower()

def capturar_proceso(driver, proceso_id):
    """Capturar HTML de un proceso"""
    url = f"{BASE_URL}/supplier/proceso_negociacion/oferta/{proceso_id}"
    print(f"\n📄 Accediendo a: {url}")
    driver.get(url)
    
    WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(3)
    
    html = driver.page_source
    
    # Guardar HTML completo
    html_path = os.path.join(CARPETA, f"diagnostico_proceso_{proceso_id}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ HTML guardado: {html_path}")
    
    # Analizar estructura
    soup = BeautifulSoup(html, "html.parser")
    
    print("\n🔍 ANÁLISIS DE ESTRUCTURA:")
    print("=" * 50)
    
    # Buscar cabecera
    cabecera = soup.find("div", class_="proceso-detalle-cabecera")
    print(f"1. div.proceso-detalle-cabecera: {'ENCONTRADO' if cabecera else 'NO ENCONTRADO'}")
    
    if cabecera:
        h2 = cabecera.find("h2")
        print(f"   └─ h2: {'ENCONTRADO' if h2 else 'NO ENCONTRADO'} -> '{h2.get_text(strip=True) if h2 else 'N/A'}'")
        
        subtitulo = cabecera.find("p", class_="subtitulo")
        print(f"   └─ p.subtitulo: {'ENCONTRADO' if subtitulo else 'NO ENCONTRADO'} -> '{subtitulo.get_text(strip=True) if subtitulo else 'N/A'}'")
        
        col7 = cabecera.find("div", class_="col-sm-7")
        print(f"   └─ div.col-sm-7: {'ENCONTRADO' if col7 else 'NO ENCONTRADO'}")
    
    # Buscar alternativas
    print("\n2. BUSCANDO ALTERNATIVAS:")
    
    # Buscar cualquier div con "proceso" en la clase
    divs_proceso = soup.find_all("div", class_=lambda x: x and "proceso" in str(x).lower() if x else False)
    print(f"   Divs con 'proceso' en clase: {len(divs_proceso)}")
    for i, div in enumerate(divs_proceso[:3]):
        clases = " ".join(div.get("class", []))
        texto = div.get_text(strip=True)[:80]
        print(f"      [{i}] clases='{clases}' -> '{texto}...'")
    
    # Buscar todos los h1, h2, h3
    print("\n3. ENCABEZADOS ENCONTRADOS:")
    for tag in ["h1", "h2", "h3"]:
        elementos = soup.find_all(tag)
        if elementos:
            for i, el in enumerate(elementos[:2]):
                print(f"   <{tag}>[{i}]: '{el.get_text(strip=True)[:60]}'")
    
    # Buscar paneles con información
    print("\n4. PANELES DE INFORMACIÓN:")
    paneles = soup.find_all("div", class_=lambda x: x and ("panel" in str(x).lower() or "card" in str(x).lower()) if x else False)
    print(f"   Paneles encontrados: {len(paneles)}")
    for i, panel in enumerate(paneles[:4]):
        heading = panel.find(["div", "h4", "h5"], class_=lambda x: x and ("head" in str(x).lower() or "title" in str(x).lower()) if x else False)
        if heading:
            print(f"      Panel[{i}]: '{heading.get_text(strip=True)[:40]}'")
    
    # Buscar elementos con ID de proceso
    print("\n5. BUSCANDO TEXTO DEL PROCESO:")
    texto_completo = soup.get_text()
    # Buscar patrones como "124916" o "2026-7421"
    posibles_ids = re.findall(r'\d{6}|\d{4}-\d{4}', texto_completo[:5000])
    if posibles_ids:
        print(f"   IDs encontrados: {posibles_ids[:5]}")
    
    print("\n" + "=" * 50)
    print(f"📁 Revisa el archivo: {html_path}")
    
    return html_path

class DiagnosticoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Diagnóstico Riopaila - Análisis HTML")
        self.root.geometry("800x700")
        self.root.configure(bg="#E6F3FF")
        
        # Frame principal
        p = tk.Frame(root, bg="#E6F3FF", padx=30, pady=20)
        p.pack(fill="both", expand=True)
        
        tk.Label(p, text="🔍 DIAGNÓSTICO RIOPAILA", 
                font=("Segoe UI", 16, "bold"), 
                bg="#E6F3FF", fg="#1E90FF").pack(pady=(0, 20))
        
        # Credenciales
        tk.Label(p, text="Usuario Riopaila:", bg="#E6F3FF", font=("Segoe UI", 10)).pack(anchor="w")
        self.usuario = tk.Entry(p, font=("Segoe UI", 10), width=40)
        self.usuario.pack(fill="x", pady=(0, 10))
        
        tk.Label(p, text="Contraseña Riopaila:", bg="#E6F3FF", font=("Segoe UI", 10)).pack(anchor="w")
        self.password = tk.Entry(p, font=("Segoe UI", 10), width=40, show="*")
        self.password.pack(fill="x", pady=(0, 10))
        
        tk.Label(p, text="ID del proceso (ej: 124916):", bg="#E6F3FF", font=("Segoe UI", 10)).pack(anchor="w")
        self.proceso_id = tk.Entry(p, font=("Segoe UI", 10), width=40)
        self.proceso_id.pack(fill="x", pady=(0, 20))
        
        # Botón
        self.btn = tk.Button(p, text="▶ INICIAR DIAGNÓSTICO", 
                            font=("Segoe UI", 12, "bold"),
                            bg="#1E90FF", fg="white",
                            command=self.iniciar)
        self.btn.pack(pady=10)
        
        # Log
        self.log = scrolledtext.ScrolledText(p, wrap=tk.WORD, 
                                             font=("Consolas", 9),
                                             bg="#F0F8FF", fg="#333333",
                                             height=25, state="disabled")
        self.log.pack(fill="both", expand=True, pady=10)
        
        self.driver = None
    
    def log_msg(self, msg):
        self.log.config(state="normal")
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.log.config(state="disabled")
        self.root.update()
    
    def iniciar(self):
        self.btn.config(state="disabled", text="⏳ Analizando...")
        threading.Thread(target=self.ejecutar, daemon=True).start()
    
    def ejecutar(self):
        try:
            usuario = self.usuario.get().strip()
            password = self.password.get().strip()
            proceso_id = self.proceso_id.get().strip()
            
            if not all([usuario, password, proceso_id]):
                self.log_msg("❌ Completa todos los campos")
                return
            
            self.log_msg("=" * 50)
            self.log_msg("INICIANDO DIAGNÓSTICO")
            self.log_msg("=" * 50)
            
            self.driver = crear_driver()
            
            # Login
            self.log_msg("\n🔐 Login en Riopaila...")
            login_url = f"{BASE_URL}/usuario/proveedor/login"
            self.log_msg(f"   URL: {login_url}")
            self.driver.get(login_url)
            time.sleep(3)
            
            # Guardar HTML del login para diagnóstico
            login_html = self.driver.page_source
            login_html_path = os.path.join(CARPETA, "diagnostico_login.html")
            with open(login_html_path, "w", encoding="utf-8") as f:
                f.write(login_html)
            self.log_msg(f"   HTML del login guardado: {login_html_path}")
            self.log_msg(f"   URL actual: {self.driver.current_url}")
            
            # Buscar campos del formulario
            soup_login = BeautifulSoup(login_html, "html.parser")
            inputs = soup_login.find_all("input")
            self.log_msg(f"\n   Inputs encontrados en login: {len(inputs)}")
            for inp in inputs:
                id_attr = inp.get("id", "N/A")
                name_attr = inp.get("name", "N/A")
                type_attr = inp.get("type", "N/A")
                self.log_msg(f"      - id='{id_attr}' name='{name_attr}' type='{type_attr}'")
            
            # Intentar encontrar campos de login
            try:
                # Buscar por name="username" o similar
                usuario_field = self.driver.find_element(By.NAME, "username")
                password_field = self.driver.find_element(By.NAME, "password")
                self.log_msg("   ✓ Campos encontrados por name")
            except:
                try:
                    # Buscar por tipo
                    inputs_text = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email']")
                    inputs_pass = self.driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
                    if inputs_text and inputs_pass:
                        usuario_field = inputs_text[0]
                        password_field = inputs_pass[0]
                        self.log_msg("   ✓ Campos encontrados por tipo")
                    else:
                        self.log_msg("   ✗ No se encontraron campos de login")
                        return
                except Exception as e2:
                    self.log_msg(f"   ✗ Error buscando campos: {e2}")
                    return
            
            usuario_field.send_keys(usuario)
            password_field.send_keys(password)
            password_field.submit()
            time.sleep(5)
            
            if "login" in self.driver.current_url.lower():
                self.log_msg("❌ Error en login")
                return
            
            self.log_msg("✓ Login exitoso")
            
            # Capturar proceso
            url = f"{BASE_URL}/supplier/proceso_negociacion/oferta/{proceso_id}"
            self.log_msg(f"\n📄 Accediendo a proceso...")
            self.driver.get(url)
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(3)
            
            html = self.driver.page_source
            html_path = os.path.join(CARPETA, f"diagnostico_proceso_{proceso_id}.html")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html)
            self.log_msg(f"✓ HTML guardado")
            
            # Analizar
            soup = BeautifulSoup(html, "html.parser")
            
            self.log_msg("\n" + "=" * 50)
            self.log_msg("ANÁLISIS DE ESTRUCTURA")
            self.log_msg("=" * 50)
            
            # 1. Cabecera
            cabecera = soup.find("div", class_="proceso-detalle-cabecera")
            self.log_msg(f"\n1. div.proceso-detalle-cabecera: {'ENCONTRADO ✓' if cabecera else 'NO ENCONTRADO ✗'}")
            
            if cabecera:
                h2 = cabecera.find("h2")
                self.log_msg(f"   └─ h2: {'ENCONTRADO' if h2 else 'NO ENCONTRADO'} -> '{h2.get_text(strip=True)[:50] if h2 else 'N/A'}'")
                
                subtitulo = cabecera.find("p", class_="subtitulo")
                self.log_msg(f"   └─ p.subtitulo: {'ENCONTRADO' if subtitulo else 'NO ENCONTRADO'} -> '{subtitulo.get_text(strip=True)[:50] if subtitulo else 'N/A'}'")
            
            # 2. Alternativas
            self.log_msg("\n2. BUSCANDO ALTERNATIVAS:")
            divs_proceso = soup.find_all("div", class_=lambda x: x and "proceso" in str(x).lower() if x else False)
            self.log_msg(f"   Divs con 'proceso': {len(divs_proceso)}")
            for i, div in enumerate(divs_proceso[:5]):
                clases = " ".join(div.get("class", []))
                texto = div.get_text(strip=True)[:60]
                self.log_msg(f"      [{i}] {clases[:40]} -> {texto}...")
            
            # 3. Headers
            self.log_msg("\n3. ENCABEZADOS H1/H2/H3:")
            for tag in ["h1", "h2", "h3"]:
                elementos = soup.find_all(tag)
                for i, el in enumerate(elementos[:2]):
                    self.log_msg(f"   <{tag}>[{i}]: '{el.get_text(strip=True)[:50]}'")
            
            # 4. Paneles
            self.log_msg("\n4. PANELES (div con 'panel' o 'card' en clase):")
            paneles = soup.find_all("div", class_=lambda x: x and ("panel" in str(x).lower() or "card" in str(x).lower()) if x else False)
            self.log_msg(f"   Total: {len(paneles)}")
            for i, panel in enumerate(paneles[:3]):
                clases = " ".join(panel.get("class", []))
                self.log_msg(f"   Panel[{i}]: {clases[:50]}")
            
            # 5. Buscar texto del proceso
            self.log_msg("\n5. BUSCANDO NÚMEROS DE PROCESO EN TEXTO:")
            texto = soup.get_text()
            numeros = re.findall(r'\d{6}|\d{4}-\d{4}', texto[:10000])
            if numeros:
                self.log_msg(f"   Encontrados: {list(dict.fromkeys(numeros))[:10]}")
            
            self.log_msg("\n" + "=" * 50)
            self.log_msg("✅ DIAGNÓSTICO COMPLETO")
            self.log_msg(f"📁 Archivo: {html_path}")
            self.log_msg("=" * 50)
            
        except Exception as e:
            self.log_msg(f"\n❌ ERROR: {e}")
            import traceback
            self.log_msg(traceback.format_exc())
        finally:
            self.btn.config(state="normal", text="▶ INICIAR DIAGNÓSTICO")
            if self.driver:
                self.driver.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = DiagnosticoApp(root)
    root.mainloop()
