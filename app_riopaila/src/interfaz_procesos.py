import re
import os
import sys
import time
import threading
import requests
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import csv
from openpyxl.utils import get_column_letter
import sqlite3
from PIL import Image, ImageTk, ImageDraw, ImageFilter

# Importar módulo de actualización
try:
    from actualizador import actualizar_aplicacion, verificar_actualizacion as verificar_act_modulo
    ACTUALIZADOR_DISPONIBLE = True
except ImportError:
    ACTUALIZADOR_DISPONIBLE = False
    print("⚠ Módulo de actualización no disponible")

# ── CONFIGURACIÓN ──────────────────────────────────────────────────────────────
# Detectar si estamos en desarrollo o ejecutable
if getattr(sys, 'frozen', False):
    # Ejecutable PyInstaller
    BASE_DIR = os.path.dirname(sys.executable)
    ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
else:
    # Desarrollo
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ASSETS_DIR = os.path.join(BASE_DIR, 'assets')

URL_LOGIN    = "https://rioaliados.avanti-lean.com/usuario/proveedor/login"
URL_PROCESOS = "https://rioaliados.avanti-lean.com/supplier/proceso_negociacion/"
BASE_URL     = "https://rioaliados.avanti-lean.com"
CARPETA      = os.path.join(BASE_DIR, "descargas")
os.makedirs(CARPETA, exist_ok=True)

# ── CONFIGURACIÓN AYUDA ───────────────────────────────────────────────────────
CARPETA_INSTRUCTIVO = os.path.join(BASE_DIR, "..", "multimedia", "instructivo riopaila")

# ── CONFIGURACIÓN CRM ───────────────────────────────────────────────────────────
CRM_LOGIN_URL = "https://agroparts.siesacrm.com/login/?next=/home/"
CRM_CREAR_URL = "https://agroparts.siesacrm.com/opportunities/create/?bc=true"

# ── BASE DE DATOS ─────────────────────────────────────────────────────────────
DB_PATH = os.path.join(CARPETA, "historial_descargas.db")

# ── FUNCIONES CRM ─────────────────────────────────────────────────────────────
def crear_driver_crm():
    """Crear driver para CRM con ventana visible"""
    options = Options()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=options)
    return driver

def login_crm(driver, crm_username, crm_password):
    """Login en el CRM con mejor manejo de errores"""
    try:
        print("CRM: Login...")
        driver.get(CRM_LOGIN_URL)
        
        # Esperar a que la página cargue completamente
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        time.sleep(2)
        
        # Limpiar y llenar campos
        username_field = driver.find_element(By.NAME, "username")
        username_field.clear()
        username_field.send_keys(crm_username)
        
        password_field = driver.find_element(By.NAME, "password")
        password_field.clear()
        password_field.send_keys(crm_password)
        
        # Buscar y hacer clic en el botón de login
        login_selectors = [
            "//button[contains(text(), 'Iniciar')]",
            "//button[contains(text(), 'Login')]",
            "//button[contains(text(), 'Entrar')]",
            "//input[@type='submit']",
            "//button[@type='submit']"
        ]
        
        login_success = False
        for selector in login_selectors:
            try:
                login_btn = driver.find_element(By.XPATH, selector)
                if login_btn.is_displayed():
                    login_btn.click()
                    login_success = True
                    break
            except:
                continue
        
        if not login_success:
            print("CRM: No se encontró botón de login")
            return False
        
        # Esperar a que redirija
        time.sleep(8)
        
        # Verificar si el login fue exitoso
        current_url = driver.current_url
        print(f"CRM: URL después de login: {current_url}")
        
        # Esperar a que la página principal cargue
        try:
            WebDriverWait(driver, 10).until(
                lambda d: "login" not in d.current_url.lower()
            )
        except:
            pass  # Continuar aunque no redirija
        
        return "login" not in driver.current_url.lower()
        
    except Exception as e:
        print(f"CRM: Error login: {e}")
        return False

def seleccionar_cliente_crm(driver):
    """Seleccionar cliente RIOPAILA CASTILLA SA en el CRM"""
    try:
        print("CRM: Campo Cliente Activo Asociado...")

        # 1. Scroll al campo
        driver.execute_script("""
            var el = document.getElementById('account_FK_field');
            if (el) el.scrollIntoView({block: 'center'});
        """)
        time.sleep(1)

        # 2. Clic en el toggle para abrir el select
        driver.execute_script("""
            var c = document.getElementById('account_FK_field');
            if (c) { var t = c.querySelector('span.ui-select-toggle'); if (t) t.click(); }
        """)
        print("CRM: Toggle activado")
        time.sleep(1)

        # 3. Llamar a fun_fk_refreshData directamente en el scope del controller
        print("CRM: Llamando fun_fk_refreshData('riopaila castilla')...")
        driver.execute_script("""
            var all = document.querySelectorAll('*');
            for (var i = 0; i < all.length; i++) {
                try {
                    var s = angular.element(all[i]).scope();
                    if (s && typeof s.fun_fk_refreshData === 'function') {
                        s.fun_fk_refreshData('riopaila castilla', 'accounts', 'Account', 'account');
                        s.$apply();
                        break;
                    }
                } catch(e) {}
            }
        """)
        time.sleep(1)

        # 4. Establecer el search via el isolate scope del ui-select
        driver.execute_script("""
            var c = document.getElementById('account_FK_field');
            if (c) {
                var elems = c.querySelectorAll('*');
                for (var i = 0; i < elems.length; i++) {
                    try {
                        var s = angular.element(elems[i]).isolateScope();
                        if (s && s.$select) {
                            s.$select.search = 'riopaila castilla';
                            s.$select.open = true;
                            s.$apply();
                            break;
                        }
                    } catch(e) {}
                }
            }
        """)
        print("CRM: Scope $select.search establecido")

        # 5. Escribir en el input[type=search] directamente
        try:
            input_search = driver.find_element(
                By.XPATH, "//div[@id='account_FK_field']//input[@type='search']"
            )
            driver.execute_script("arguments[0].classList.remove('ng-hide'); arguments[0].style.display='block';", input_search)
            driver.execute_script("arguments[0].focus();", input_search)
            input_search.clear()
            input_search.send_keys("riopaila castilla")
            
            # Verificar que el texto se escribió correctamente
            texto_input = input_search.get_attribute("value")
            print(f"CRM: Texto en input: '{texto_input}'")
            
            if "riopaila castilla" not in texto_input.lower():
                print("CRM: Reescribiendo con JavaScript...")
                driver.execute_script("arguments[0].value = 'riopaila castilla';", input_search)
                # Disparar eventos
                driver.execute_script("""
                    var event = new Event('input', { bubbles: true });
                    arguments[0].dispatchEvent(event);
                    var event2 = new Event('change', { bubbles: true });
                    arguments[0].dispatchEvent(event2);
                """, input_search)
            
            print("CRM: send_keys en input de busqueda: OK")
        except Exception as e:
            print(f"CRM: send_keys: {e}")

        # 6. Esperar 6 segundos para la API
        print("CRM: Esperando 6 segundos para la API...")
        time.sleep(6)

        # 7. Buscar primera opción
        print("CRM: Buscando primera opcion...")
        primera_opcion = None

        # XPath dentro del contenedor
        for selector in [
            "//div[@id='account_FK_field']//a[contains(@class,'ui-select-choices-row-inner')]",
            "//div[@id='account_FK_field']//li[contains(@class,'ui-select-choices-row')]",
        ]:
            try:
                opciones = driver.find_elements(By.XPATH, selector)
                visibles = [o for o in opciones if o.is_displayed() and o.text.strip()]
                if visibles:
                    primera_opcion = visibles[0]
                    print(f"CRM: XPath: '{primera_opcion.text.strip()[:60]}'")
                    break
            except:
                continue

        # 8. Clic en la primera opción
        if primera_opcion:
            texto = primera_opcion.text.strip()
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", primera_opcion)
            time.sleep(0.5)
            try:
                ActionChains(driver).move_to_element(primera_opcion).click().perform()
            except:
                driver.execute_script("arguments[0].click();", primera_opcion)
            time.sleep(2)
            
            # Verificar que el cliente se guardó correctamente
            try:
                # Intentar diferentes selectores para encontrar el texto del cliente seleccionado
                selectores = [
                    "//div[@id='account_FK_field']//span[@class='ui-select-match-text']",
                    "//div[@id='account_FK_field']//span[contains(@class,'ui-select-match')]",
                    "//div[@id='account_FK_field']//div[contains(@class,'ui-select-match')]",
                    "//div[@id='account_FK_field']//span[contains(text(),'RIOPAILA')]"
                ]
                
                valor_guardado = ""
                for selector in selectores:
                    try:
                        campo_cliente = driver.find_element(By.XPATH, selector)
                        valor_guardado = campo_cliente.text.strip()
                        if valor_guardado:
                            break
                    except:
                        continue
                
                print(f"CRM: Valor guardado en campo: '{valor_guardado}'")
                
                # Si el campo muestra "Digite información", intentar seleccionar nuevamente
                if valor_guardado and "Digite informaci" in valor_guardado:
                    print("CRM: El campo muestra placeholder. Intentando segunda selección...")
                    time.sleep(2)  # Más espera
                    
                    # Intentar método alternativo: JavaScript directo
                    try:
                        print("CRM: Intentando selección con JavaScript directo...")
                        driver.execute_script("""
                            var c = document.getElementById('account_FK_field');
                            if (c) {
                                var opciones = c.querySelectorAll('a.ui-select-choices-row-inner');
                                if (opciones.length > 0) {
                                    // Disparar click directamente con JavaScript
                                    opciones[0].click();
                                    // También disparar eventos Angular si existen
                                    angular.element(opciones[0]).scope().$apply();
                                }
                            }
                        """)
                        time.sleep(3)
                        
                        # Verificar nuevamente
                        for selector in selectores:
                            try:
                                campo_cliente = driver.find_element(By.XPATH, selector)
                                valor_guardado = campo_cliente.text.strip()
                                if valor_guardado and "Digite informaci" not in valor_guardado:
                                    print(f"CRM: Éxito con JavaScript: '{valor_guardado}'")
                                    break
                            except:
                                continue
                        
                        print(f"CRM: Valor después de JavaScript: '{valor_guardado}'")
                        
                        # Último intento: hacer clic en el dropdown cerrado y abrirlo de nuevo
                        if valor_guardado and "Digite informaci" in valor_guardado:
                            print("CRM: Último intento - reabrir dropdown...")
                            driver.execute_script("""
                                var c = document.getElementById('account_FK_field');
                                if (c) { 
                                    var t = c.querySelector('span.ui-select-toggle'); 
                                    if (t) { 
                                        t.click(); // Cerrar
                                        setTimeout(() => {
                                            t.click(); // Reabrir
                                            setTimeout(() => {
                                                var opciones = c.querySelectorAll('a.ui-select-choices-row-inner');
                                                if (opciones.length > 0) {
                                                    opciones[0].click();
                                                }
                                            }, 1000);
                                        }, 500);
                                    }
                                }
                            """)
                            time.sleep(4)
                            
                            # Verificación final
                            for selector in selectores:
                                try:
                                    campo_cliente = driver.find_element(By.XPATH, selector)
                                    valor_guardado = campo_cliente.text.strip()
                                    if valor_guardado and "Digite informaci" not in valor_guardado:
                                        break
                                except:
                                    continue
                            
                            print(f"CRM: Valor final: '{valor_guardado}'")
                            
                    except Exception as e:
                        print(f"CRM: Error en métodos alternativos: {e}")
                
                if valor_guardado and valor_guardado != "" and "Digite informaci" not in valor_guardado:
                    print(f"CRM: *** Cliente seleccionado: '{texto[:60]}' ***")
                    return True
                else:
                    print("CRM: ERROR: El cliente no se guardó en el campo")
                    return False
            except Exception as e:
                print(f"CRM: ERROR verificando campo: {e}")
                return False
        else:
            print("CRM: No se encontró la opción del cliente")
            return False
            
    except Exception as e:
        print(f"CRM: Error seleccionando cliente: {e}")
        return False

def crear_oportunidad_con_datos(driver, datos_procesos, excel_path):
    """Crear oportunidad en CRM con datos consolidados de Riopaila"""
    try:
        print("CRM: Navegando al formulario de creacion...")
        driver.get(CRM_CREAR_URL)
        time.sleep(3)
        
        # Nombre consolidado con fecha del día
        total_procesos = len(datos_procesos)
        total_items = sum(len(items) for _, items in datos_procesos)
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        nombre = f"PROCESOS RIOPAILA - {fecha_hoy} - {total_procesos} procesos - {total_items} ítems"
        
        try:
            driver.find_element(By.NAME, "name").send_keys(nombre)
            print(f"CRM: Nombre: OK - '{nombre}'")
        except:
            print("CRM: Error en nombre")
        
        # Items
        try:
            # Intentar diferentes nombres para el campo items
            items_selectors = [
                "//input[@name='items']",
                "//input[@name='item_count']", 
                "//input[@name='number_items']",
                "//input[contains(@name, 'item')]",
                "//input[contains(@placeholder, 'items') or contains(@placeholder, 'ítems')]"
            ]
            
            for selector in items_selectors:
                try:
                    items_field = driver.find_element(By.XPATH, selector)
                    items_field.clear()
                    items_field.send_keys(str(total_items))
                    print(f"CRM: Items: OK (usando {selector})")
                    break
                except:
                    continue
            else:
                print("CRM: No se encontró campo items")
        except Exception as e:
            print(f"CRM: Error en items: {e}")
        
        # Cliente
        if not seleccionar_cliente_crm(driver):
            print("CRM: Error seleccionando cliente")
            return None
        
        # Extraer fecha límite de los datos de Riopaila
        fecha_limite_riopaila = None
        print(f"CRM: Procesando {len(datos_procesos)} procesos para encontrar fecha límite...")
        
        for proceso_id, items in datos_procesos:
            print(f"CRM: Proceso {proceso_id} - {len(items)} ítems")
            
            # La fecha límite está en el diccionario del proceso (proceso_id), no en los ítems
            if isinstance(proceso_id, dict):
                print(f"CRM:  Campos del proceso: {list(proceso_id.keys())}")
                for key, value in proceso_id.items():
                    # Buscar específicamente "Fecha límite de oferta"
                    if key == "Fecha límite de oferta" or "fecha límite de oferta" in key.lower():
                        if value and isinstance(value, str):
                            print(f"CRM:  Encontrado '{key}': '{value}'")
                            # Intentar parsear diferentes formatos de fecha
                            try:
                                # Limpiar el valor de caracteres extraños
                                fecha_str = value.strip()
                                print(f"CRM:  Parseando fecha: '{fecha_str}'")
                                
                                # Extraer solo la parte de la fecha (sin hora)
                                if " " in fecha_str:
                                    fecha_str = fecha_str.split(" ")[0]
                                
                                # Formato DD-MM-YYYY (el que encontramos)
                                if "-" in fecha_str and len(fecha_str.split("-")) == 3:
                                    partes = fecha_str.split("-")
                                    if len(partes[0]) == 2 and len(partes[1]) == 2 and len(partes[2]) == 4:
                                        dia, mes, año = partes[0], partes[1], partes[2]
                                        fecha_limite_riopaila = f"{año}-{mes}-{dia}"
                                        print(f"CRM: Fecha límite encontrada (DD-MM-YYYY): {fecha_limite_riopaila}")
                                        break
                                # Formato DD/MM/YYYY
                                elif "/" in fecha_str:
                                    partes = fecha_str.split("/")
                                    if len(partes) == 3:
                                        dia, mes, año = partes[0], partes[1], partes[2]
                                        if len(año) == 2:
                                            año = "20" + año
                                        fecha_limite_riopaila = f"{año}-{mes.zfill(2)}-{dia.zfill(2)}"
                                        print(f"CRM: Fecha límite encontrada (DD/MM/YYYY): {fecha_limite_riopaila}")
                                        break
                            except Exception as e:
                                print(f"CRM: Error parseando fecha '{value}': {e}")
                                continue
                
                if fecha_limite_riopaila:
                    break
        
        # Si no encontramos fecha límite, usar fecha actual + 30 días
        if not fecha_limite_riopaila:
            fecha_limite = datetime.now() + timedelta(days=30)
            fecha_limite_str = fecha_limite.strftime("%Y-%m-%d %H:%M")
            print("CRM: Usando fecha límite por defecto (+30 días)")
        else:
            fecha_limite_str = f"{fecha_limite_riopaila} 23:59"
            print(f"CRM: Usando fecha límite de Riopaila: {fecha_limite_str}")
        
        # Fecha Y Hora De Correo Recibido - usando método del script original
        fecha_ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
        llenar_dx_fecha(driver, "Fecha Y Hora De Correo Recibido", fecha_ahora)

        # Fecha Limite Envio De Oferta - usando fecha de Riopaila o por defecto
        llenar_dx_fecha(driver, "Fecha Limite Envio De Oferta", fecha_limite_str)

        # Origen De La Oportunidad - usando método del script original
        seleccionar_caret(driver, "Origen De La Oportunidad")

        # Etapas De la Oportunidad - usando método del script original
        seleccionar_caret(driver, "Etapas De la Oportunidad")
        
        # Screenshot antes de enviar
        driver.save_screenshot("oportunidad_antes.png")
        print("CRM: Screenshot guardado: oportunidad_antes.png")
        
        # Debug: mostrar todos los campos del formulario
        all_fields = driver.execute_script("""
            var inputs = document.querySelectorAll('input, select, textarea');
            var result = [];
            for (var i = 0; i < inputs.length; i++) {
                var field = inputs[i];
                if (field.offsetWidth > 0 && field.offsetHeight > 0) {
                    result.push({
                        name: field.name || '',
                        id: field.id || '',
                        type: field.type || '',
                        placeholder: field.placeholder || '',
                        class: field.className || '',
                        ng_model: field.getAttribute('ng-model') || '',
                        value: field.value || ''
                    });
                }
            }
            return result;
        """)
        print(f"CRM: Campos visibles: {len(all_fields)}")
        for i, field in enumerate(all_fields[:10]):  # Mostrar primeros 10
            print(f"  {i+1}. Name: '{field.get('name', '')}' ID: '{field.get('id', '')}' Type: {field.get('type', '')} Placeholder: '{field.get('placeholder', '')}' ng-model: '{field.get('ng_model', '')}'")
        
        # Debug: mostrar todas las etiquetas (labels) para entender el formulario
        all_labels = driver.execute_script("""
            var labels = document.querySelectorAll('label');
            var result = [];
            for (var i = 0; i < labels.length; i++) {
                var label = labels[i];
                if (label.offsetWidth > 0 && label.offsetHeight > 0) {
                    var text = label.textContent.trim();
                    if (text) {
                        result.push(text);
                    }
                }
            }
            return result;
        """)
        print(f"CRM: Labels visibles: {len(all_labels)}")
        for i, label in enumerate(all_labels):
            print(f"  {i+1}. '{label}'")
        
        # Debug: mostrar todos los botones visibles
        all_buttons = driver.execute_script("""
            var buttons = document.querySelectorAll('button, input[type="submit"], input[type="button"]');
            var result = [];
            for (var i = 0; i < buttons.length; i++) {
                var btn = buttons[i];
                if (btn.offsetWidth > 0 && btn.offsetHeight > 0) {
                    result.push({
                        text: btn.textContent.trim(),
                        type: btn.type,
                        class: btn.className,
                        id: btn.id
                    });
                }
            }
            return result;
        """)
        print(f"CRM: Botones visibles: {len(all_buttons)}")
        for i, btn in enumerate(all_buttons[:5]):  # Mostrar primeros 5
            print(f"  {i+1}. Text: '{btn.get('text', '')}' Type: {btn.get('type', '')} Class: {btn.get('class', '')[:50]}")
        
        # 10. Guardar - usando método del script original
        print("CRM: Enviando formulario...")
        driver.execute_script("document.getElementById('top_bar_button_save_record').click();")
        time.sleep(5)
        
        # Screenshot después de enviar
        driver.save_screenshot("oportunidad_despues_envio.png")
        print("CRM: Screenshot guardado: oportunidad_despues_envio.png")
        
        # Verificar si se creó
        time.sleep(5)
        current_url = driver.current_url
        print(f"CRM: URL actual después de envío: {current_url}")
        
        # Esperar un poco más y verificar de nuevo
        time.sleep(3)
        current_url = driver.current_url
        print(f"CRM: URL actual después de espera: {current_url}")
        
        # Verificar múltiples patrones de URLs de éxito
        success_patterns = [
            "opportunities/detail/",
            "opportunity/detail/",
            "/detail/",
            "opportunities/view/",
            "opportunities/show/"
        ]
        
        created = any(pattern in current_url for pattern in success_patterns)
        
        if created:
            print(f"CRM: *** OPORTUNIDAD CREADA EXITOSAMENTE ***")
            print(f"CRM: URL: {current_url}")
            
            # Screenshot después de crear
            driver.save_screenshot("oportunidad_creada.png")
            print("CRM: Screenshot guardado: oportunidad_creada.png")
            
            return current_url
        else:
            print("CRM: ERROR: No se redirigió al detalle de la oportunidad")
            print(f"CRM: URL actual: {current_url}")
            
            # Verificar si hay mensajes de error
            error_elements = driver.execute_script("""
                var errors = document.querySelectorAll('.alert, .error, .message, .notification');
                var result = [];
                for (var i = 0; i < errors.length; i++) {
                    var el = errors[i];
                    if (el.offsetWidth > 0 && el.offsetHeight > 0) {
                        result.push(el.textContent.trim());
                    }
                }
                return result;
            """)
            
            if error_elements:
                print("CRM: Mensajes de error encontrados:")
                for error in error_elements[:3]:
                    print(f"  - {error}")
            
            # Screenshot para depuración
            driver.save_screenshot("oportunidad_error.png")
            print("CRM: Screenshot guardado: oportunidad_error.png")
            
            return None
            
    except Exception as e:
        print(f"CRM: Error creando oportunidad: {e}")
        return None

def llenar_dx_fecha(driver, label_texto, fecha_str):
    """Llenar campo fecha DevExpress buscandolo por su label"""
    try:
        print(f"CRM: Campo '{label_texto}'...")
        wait = WebDriverWait(driver, 10)

        campo = driver.find_element(By.XPATH,
            f"//label[contains(text(),'{label_texto}')]//following::input[contains(@class,'dx-texteditor-input')][1]"
        )
        ActionChains(driver).move_to_element(campo).click().perform()
        time.sleep(1)

        campo.clear()
        campo.send_keys(fecha_str)
        time.sleep(1)

        from selenium.webdriver.common.keys import Keys
        campo.send_keys(Keys.TAB)
        time.sleep(1)

        print(f"CRM: *** Fecha establecida: '{fecha_str}' ***")
        return True
    except Exception as e:
        print(f"CRM: Error en campo fecha '{label_texto}': {e}")
        return False

def seleccionar_caret(driver, label_texto):
    """Clic en caret de campo ui-select y selecciona la primera opcion valida"""
    try:
        print(f"CRM: Campo '{label_texto}'...")
        wait = WebDriverWait(driver, 10)

        caret = driver.find_element(By.XPATH,
            f"//label[contains(text(),'{label_texto}')]//following::i[contains(@class,'caret') and @ng-click][1]"
        )
        ActionChains(driver).move_to_element(caret).click().perform()
        time.sleep(2)

        opciones = wait.until(EC.visibility_of_any_elements_located(
            (By.XPATH, "//a[contains(@class,'ui-select-choices-row-inner')]")
        ))

        for opcion in opciones:
            texto = opcion.text.strip()
            if texto and "--" not in texto and "Seleccione" not in texto:
                ActionChains(driver).move_to_element(opcion).click().perform()
                print(f"CRM: *** Seleccionado: '{texto}' ***")
                time.sleep(2)
                driver.execute_script("document.body.click();")
                time.sleep(1)
                return True

        return False
    except Exception as e:
        print(f"CRM: Error en campo '{label_texto}': {e}")
        return False

def subir_excel_a_oportunidad(driver, oportunidad_url, excel_path):
    """Subir archivo Excel al detalle de la oportunidad"""
    try:
        print(f"CRM: Navegando a oportunidad: {oportunidad_url}")
        driver.get(oportunidad_url)
        time.sleep(3)
        
        # Buscar y hacer clic en el botón de adjuntos
        try:
            print("CRM: Esperando a que cargue la página completamente...")
            time.sleep(3)
            
            # Scroll hacia abajo para asegurar que el botón sea visible
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Buscar el botón de adjuntos con múltiples métodos
            adjunto_btn = None
            
            # Método 1: Por ID
            try:
                adjunto_btn = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "id_new_icon_opportunities_attachments"))
                )
                print("CRM: Botón de adjuntos encontrado por ID")
            except:
                pass
            
            # Método 2: Por CSS selector
            if not adjunto_btn:
                try:
                    adjunto_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "i[ng-click*='inline_create'][title*='Nuevo']"))
                    )
                    print("CRM: Botón de adjuntos encontrado por CSS selector")
                except:
                    pass
            
            # Método 3: Por XPath buscando el icono +
            if not adjunto_btn:
                try:
                    adjunto_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//i[contains(@class,'fa-plus') and contains(@ng-click,'inline_create')]"))
                    )
                    print("CRM: Botón de adjuntos encontrado por XPath fa-plus")
                except:
                    pass
            
            # Método 4: JavaScript directo
            if not adjunto_btn:
                try:
                    adjunto_btn = driver.execute_script("""
                        var elements = document.querySelectorAll('i[ng-click*="inline_create"]');
                        for (var i = 0; i < elements.length; i++) {
                            if (elements[i].offsetWidth > 0 && elements[i].offsetHeight > 0) {
                                return elements[i];
                            }
                        }
                        return null;
                    """)
                    if adjunto_btn:
                        print("CRM: Botón de adjuntos encontrado con JavaScript")
                except:
                    pass
            
            if adjunto_btn:
                # Hacer scroll al botón
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", adjunto_btn)
                time.sleep(1)
                
                # Intentar hacer clic
                try:
                    adjunto_btn.click()
                    print("CRM: Botón de adjuntos clickeado")
                except:
                    driver.execute_script("arguments[0].click();", adjunto_btn)
                    print("CRM: Botón de adjuntos clickeado con JavaScript")
                
                time.sleep(2)
            else:
                print("CRM: No se encontró ningún botón de adjuntos")
                return False
                
        except Exception as e:
            print(f"CRM: Error buscando botón adjuntos: {e}")
            return False
        
        # Buscar input de archivo
        try:
            # Esperar a que aparezca el input de archivo
            file_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='file']"))
            )
            
            # Enviar la ruta del archivo Excel
            file_input.send_keys(os.path.abspath(excel_path))
            print(f"CRM: Archivo Excel seleccionado: {excel_path}")
            time.sleep(2)
            
            # Buscar botón para subir/guardar
            try:
                # Botones comunes para subir archivos
                upload_selectors = [
                    "//button[contains(text(), 'Subir')]",
                    "//button[contains(text(), 'Guardar')]", 
                    "//button[contains(text(), 'Upload')]",
                    "//button[contains(text(), 'Save')]",
                    "//input[@type='submit']",
                    "//button[@type='submit']"
                ]
                
                for selector in upload_selectors:
                    try:
                        btn = driver.find_element(By.XPATH, selector)
                        if btn.is_displayed():
                            btn.click()
                            print(f"CRM: Botón subir clickeado: {selector}")
                            break
                    except:
                        continue
                
                time.sleep(3)
                print("CRM: Archivo Excel subido exitosamente")
                return True
                
            except Exception as e:
                print(f"CRM: Error haciendo clic en botón subir: {e}")
                return False
                
        except Exception as e:
            print(f"CRM: Error buscando input de archivo: {e}")
            return False
            
    except Exception as e:
        print(f"CRM: Error subiendo Excel: {e}")
        return False

def init_database():
    """Inicializar la base de datos SQLite con tablas completas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabla de historial de descargas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historial_descargas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            filepath TEXT NOT NULL,
            filesize INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            procesos_count INTEGER DEFAULT 0,
            execution_time INTEGER DEFAULT 0,
            status TEXT DEFAULT 'completed',
            fecha_descarga DATE DEFAULT CURRENT_DATE
        )
    ''')
    
    # Tabla consolidada por fechas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS consolidado_diario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE UNIQUE NOT NULL,
            total_descargas INTEGER DEFAULT 0,
            total_procesos INTEGER DEFAULT 0,
            total_tiempo_ejecucion INTEGER DEFAULT 0,
            tamaño_total_archivos INTEGER DEFAULT 0,
            exitosas INTEGER DEFAULT 0,
            fallidas INTEGER DEFAULT 0,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabla para guardar datos de cada descarga individual
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS datos_descargas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descarga_id INTEGER NOT NULL,
            codigo_proceso TEXT NOT NULL,
            nombre_proceso TEXT,
            codigo_item TEXT,
            descripcion_item TEXT,
            organizacion TEXT,
            cantidad TEXT,
            homologado TEXT,
            referencia_homologacion TEXT,
            fecha_descarga DATE DEFAULT CURRENT_DATE,
            FOREIGN KEY (descarga_id) REFERENCES historial_descargas (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_download_record(filename, filepath, filesize, procesos_count=0, execution_time=0, status='completed'):
    """Agregar un registro de descarga a la base de datos"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO historial_descargas 
        (filename, filepath, filesize, procesos_count, execution_time, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (filename, filepath, filesize, procesos_count, execution_time, status))
    
    descarga_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Actualizar consolidado diario
    update_daily_consolidated(status, procesos_count, execution_time, filesize)
    
    return descarga_id

def update_daily_consolidated(status, procesos_count, execution_time, filesize):
    """Actualizar la tabla consolidada diaria"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    fecha_actual = datetime.now().date()
    
    # Insertar o actualizar el registro del día
    cursor.execute('''
        INSERT OR REPLACE INTO consolidado_diario 
        (fecha, total_descargas, total_procesos, total_tiempo_ejecucion, tamaño_total_archivos, exitosas, fallidas)
        VALUES (
            COALESCE((SELECT fecha FROM consolidado_diario WHERE fecha = ?), ?),
            COALESCE((SELECT total_descargas FROM consolidado_diario WHERE fecha = ?), 0) + 1,
            COALESCE((SELECT total_procesos FROM consolidado_diario WHERE fecha = ?), 0) + ?,
            COALESCE((SELECT total_tiempo_ejecucion FROM consolidado_diario WHERE fecha = ?), 0) + ?,
            COALESCE((SELECT tamaño_total_archivos FROM consolidado_diario WHERE fecha = ?), 0) + ?,
            COALESCE((SELECT exitosas FROM consolidado_diario WHERE fecha = ?), 0) + CASE WHEN ? = 'completed' THEN 1 ELSE 0 END,
            COALESCE((SELECT fallidas FROM consolidado_diario WHERE fecha = ?), 0) + CASE WHEN ? = 'error' THEN 1 ELSE 0 END
        )
    ''', (fecha_actual, fecha_actual, fecha_actual, fecha_actual, procesos_count, 
          fecha_actual, execution_time, fecha_actual, filesize, 
          fecha_actual, status, fecha_actual, status))
    
    conn.commit()
    conn.close()

def save_download_data(descarga_id, todos_procesos):
    """Guardar los datos detallados de una descarga"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    fecha_actual = datetime.now().date()
    
    for datos_proceso, items in todos_procesos:
        codigo_proceso = datos_proceso.get("Código del proceso", "")
        nombre_proceso = datos_proceso.get("Número de proceso", "")
        
        for item in items:
            cursor.execute('''
                INSERT INTO datos_descargas 
                (descarga_id, codigo_proceso, nombre_proceso, codigo_item, descripcion_item, 
                 organizacion, cantidad, homologado, referencia_homologacion, fecha_descarga)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                descarga_id,
                codigo_proceso,
                nombre_proceso,
                item.get("Código del ítem", ""),
                item.get("Descripción del ítem", ""),
                item.get("Organización", ""),
                item.get("Cantidad", ""),
                item.get("¿Homologado?", ""),
                str(item.get("Referencias homologación", [])),
                fecha_actual
            ))
    
    conn.commit()
    conn.close()

def get_daily_consolidated(fecha_inicio=None, fecha_fin=None):
    """Obtener datos consolidados por rango de fechas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if fecha_inicio and fecha_fin:
        cursor.execute('''
            SELECT * FROM consolidado_diario 
            WHERE fecha BETWEEN ? AND ? 
            ORDER BY fecha DESC
        ''', (fecha_inicio, fecha_fin))
    else:
        cursor.execute('''
            SELECT * FROM consolidado_diario 
            ORDER BY fecha DESC 
            LIMIT 30
        ''')
    
    records = cursor.fetchall()
    conn.close()
    return records

def get_download_details(descarga_id):
    """Obtener detalles de una descarga específica"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM datos_descargas 
        WHERE descarga_id = ?
        ORDER BY codigo_proceso, codigo_item
    ''', (descarga_id,))
    
    records = cursor.fetchall()
    conn.close()
    return records

def get_download_history(limit=10):
    """Obtener el historial de descargas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, filename, filepath, filesize, created_at, 
               procesos_count, execution_time, status
        FROM historial_descargas 
        ORDER BY created_at DESC 
        LIMIT ?
    ''', (limit,))
    
    records = cursor.fetchall()
    conn.close()
    
    return records

def delete_download_record(record_id):
    """Eliminar un registro del historial"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM historial_descargas WHERE id = ?', (record_id,))
    
    conn.commit()
    conn.close()

# Inicializar la base de datos al iniciar
init_database()

COLOR_HEADER_GRAL  = "1F3864"
COLOR_HEADER_ITEMS = "C00000"
COLOR_PROCESO      = "2E4057"
COLOR_BLANCO       = "FFFFFF"
COLOR_GRIS_CLARO   = "F2F2F2"

# ── LÓGICA DE EXTRACCIÓN ───────────────────────────────────────────────────────
def login_requests(usuario, password):
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    resp  = session.get(URL_LOGIN, timeout=15)
    match = re.search(r'csrfmiddlewaretoken["\'\s]+value=["\']([^"\']+)', resp.text)
    if not match:
        match = re.search(r'name=["\']csrfmiddlewaretoken["\'][^>]*value=["\']([^"\']+)', resp.text)
    csrf = match.group(1)
    resp2 = session.post(URL_LOGIN, data={
        "csrfmiddlewaretoken": csrf, "username": usuario, "password": password
    }, headers={"Referer": URL_LOGIN}, allow_redirects=True, timeout=15)
    if "login" in resp2.url.lower():
        raise Exception("Login fallido. Verifica credenciales.")
    return session

def crear_driver_headless():
    opciones = Options()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--disable-notifications")
    opciones.add_argument("--disable-gpu")
    opciones.add_argument("--disable-extensions")
    opciones.add_argument("--disable-background-networking")
    opciones.add_argument("--blink-settings=imagesEnabled=false")
    opciones.add_argument("--window-size=1920,1080")
    # "eager" evita que driver.get() espere recursos que nunca terminan de cargar
    opciones.page_load_strategy = "eager"
    driver = webdriver.Chrome(options=opciones)
    driver.set_page_load_timeout(60)
    driver.set_script_timeout(60)
    return driver

def transferir_cookies(session, driver):
    driver.get(BASE_URL)
    time.sleep(2)
    for c in session.cookies:
        try:
            driver.add_cookie({"name": c.name, "value": c.value,
                               "domain": "rioaliados.avanti-lean.com", "path": "/"})
        except: pass

def _cambiar_paginacion_todos(driver):
    """Cambia paginación a 'Todos' via JS."""
    try:
        driver.execute_script("""
            var sel = document.getElementById('id_paginacion');
            if (sel) {
                sel.value = '-1';
                sel.dispatchEvent(new Event('change', {bubbles: true}));
            }
        """)
        time.sleep(6)
    except Exception:
        pass

def _limpiar_filtro_estado_oferta(driver):
    """Abre el filtro de estado_oferta y selecciona 'Todos' para mostrar todos los procesos."""
    try:
        from selenium.webdriver.common.keys import Keys
        
        # 1. Forzar visibilidad del botón de menú via JS
        driver.execute_script("""
            var header = document.querySelector(".ag-header-cell[col-id='estado_oferta']");
            if (header) {
                header.classList.add('ag-column-menu-visible');
                var btn = header.querySelector('.ag-header-menu-button, .ag-header-cell-menu-button');
                if (btn) {
                    btn.style.opacity = '1';
                    btn.style.display = 'block';
                    btn.style.visibility = 'visible';
                }
            }
        """)
        time.sleep(0.5)

        # 2. Hacer click en el botón de menú del header
        header = driver.find_element(By.CSS_SELECTOR, ".ag-header-cell[col-id='estado_oferta']")
        menu_btns = header.find_elements(By.CSS_SELECTOR,
            ".ag-header-menu-button, .ag-header-cell-menu-button, .ag-icon-menu, .ag-icon-filter")
        if not menu_btns:
            # Si no hay botón, intentar click directo en el header
            driver.execute_script("arguments[0].click();", header)
        else:
            driver.execute_script("arguments[0].click();", menu_btns[0])
        time.sleep(2)

        # 3. Guardar HTML del popup para depuración
        popup_html = driver.execute_script("""
            var popups = document.querySelectorAll('.ag-popup, .ag-menu, .ag-column-menu');
            if (popups.length > 0) {
                return popups[0].outerHTML;
            }
            return 'no popup found';
        """)
        
        # 4. Buscar y hacer click en "Todos"
        todos_clicked = False
        todos_btns = driver.find_elements(By.XPATH,
            "//div[normalize-space()='Todos'] | //span[normalize-space()='Todos'] | //label[normalize-space()='Todos']")
        if todos_btns:
            driver.execute_script("arguments[0].click();", todos_btns[0])
            time.sleep(0.5)
            todos_clicked = True
        else:
            # Buscar checkboxes con "Todos"
            checkboxes = driver.find_elements(By.CSS_SELECTOR, ".ag-set-filter-item input[type='checkbox']")
            for cb in checkboxes:
                try:
                    label_el = cb.find_element(By.XPATH, "..")
                    label = label_el.text.strip()
                    if "Todos" in label or "All" in label:
                        driver.execute_script("arguments[0].click();", cb)
                        time.sleep(0.5)
                        todos_clicked = True
                        break
                except: continue

        # 5. Presionar Apply/OK
        for txt in ["Aplicar", "Apply", "OK", "Aceptar"]:
            btns = driver.find_elements(By.XPATH,
                f"//button[normalize-space()='{txt}'] | //span[normalize-space()='{txt}']")
            if btns:
                driver.execute_script("arguments[0].click();", btns[0])
                time.sleep(0.5)
                break

        # 6. Cerrar popup
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        time.sleep(1)
        
        # 7. Log para depuración
        print(f"[DEBUG] Filtro estado_oferta - menu_btns={len(menu_btns)} todos_clicked={todos_clicked}")
        if "no popup found" in popup_html:
            print("[DEBUG] No se encontró popup de filtro")
        else:
            print(f"[DEBUG] Popup encontrado: {len(popup_html)} chars")
            
    except Exception as e:
        print(f"[DEBUG] Error en filtro estado_oferta: {e}")
        pass

def obtener_todos_ids(driver):
    """Devuelve lista de IDs y dict {codigo: id} con scroll humano lento."""
    # Reintentar la navegación: a veces el renderer de Chrome tarda demasiado
    # en responder ("Timed out receiving message from renderer")
    for intento in range(2):
        try:
            driver.get(URL_PROCESOS)
            break
        except Exception:
            if intento == 1:
                raise
            time.sleep(3)
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(5)
    _cambiar_paginacion_todos(driver)  # paginación a "Todos"
    
    ids = []
    codigo_map = {}  # {codigo_proceso: row_id}
    scroll_step = 300  # pixeles por scroll
    current_scroll = 0
    max_scroll = 10000  # límite de seguridad
    no_new_content_count = 0
    
    while current_scroll < max_scroll:
        # Esperar a que renderice el contenido actual
        time.sleep(1)
        
        # Leer todas las filas visibles
        filas = driver.find_elements(By.CSS_SELECTOR, ".ag-row[row-id]")
        
        # Procesar filas nuevas
        new_ids = 0
        for f in filas:
            rid = f.get_attribute("row-id")
            if rid and rid.isdigit() and rid not in ids:
                ids.append(rid)
                # Extraer código de la columna
                celdas = f.find_elements(By.CSS_SELECTOR, ".ag-cell[col-id='codigo']")
                if celdas:
                    cod = celdas[0].text.strip()
                    if cod:
                        codigo_map[cod] = rid
                new_ids += 1
        
        # Si no encontramos nuevas filas en este ciclo
        if new_ids == 0:
            no_new_content_count += 1
            if no_new_content_count >= 10:  # 10 ciclos sin contenido nuevo
                break
        else:
            no_new_content_count = 0
        
        # Scroll suave como humano
        driver.execute_script(f"""
            var grid = document.querySelector('.ag-body-viewport');
            if (grid) {{
                grid.scrollTop = {current_scroll};
            }}
        """)
        current_scroll += scroll_step
        time.sleep(0.8)  # esperar renderizado
        
        # Verificar si llegamos al final del scroll
        scroll_height = driver.execute_script("""
            var grid = document.querySelector('.ag-body-viewport');
            return grid ? grid.scrollHeight : 0;
        """)
        if current_scroll >= scroll_height:
            break
    
    return ids, codigo_map

def _parsear_tabla_homologacion(tabla, resultado, log_fn=None):
    """Extrae TODAS las referencias de homologación de una tabla HTML con múltiples filas por código."""
    # Primero recolectar todas las filas por código
    filas_por_codigo = {}
    
    for tr in tabla.find_all("tr"):
        td_cod  = tr.find("td", class_="columna-codigo")
        td_item = tr.find("td", class_="columna-item")
        if not td_cod or not td_item:
            continue
            
        codigo = td_cod.get_text(strip=True)
        
        # Extraer todo el texto de la celda item
        texto_item = td_item.get_text(strip=True)
        
        # Guardar esta fila para procesar después
        if codigo not in filas_por_codigo:
            filas_por_codigo[codigo] = []
        filas_por_codigo[codigo].append(texto_item)
        
        if log_fn:
            log_fn(f"[DEBUG] Código: {codigo} | Texto item: '{texto_item}'")
    
    # Ahora procesar cada código y sus filas
    for codigo, textos in filas_por_codigo.items():
        if log_fn:
            log_fn(f"[DEBUG] Procesando código {codigo} con {len(textos)} filas")
        
        # Recolectar todas las referencias
        referencias = []
        tiene_no_homologada = False

        i = 0
        while i < len(textos):
            texto = textos[i].strip()

            if not texto:
                i += 1
                continue

            if "MARCA NO HOMOLOGADA" in texto.upper():
                tiene_no_homologada = True
                if log_fn:
                    log_fn(f"[DEBUG] Encontrada fila no homologada: '{texto}'")
                i += 1
                continue

            ref_info = {"referencia": "", "descripcion": "", "homologado": "SÍ"}

            # Si la línea termina en ':' y hay una línea siguiente, forman un par
            # Ej: "ACOPLE ESTRIADO 0300048145 JOHN DEERE :"  +  "AXT-11319 - JOHN DEERE"
            if texto.endswith(":") and (i + 1) < len(textos):
                descripcion = texto.rstrip(":").strip()
                siguiente   = textos[i + 1].strip()
                ref_info["descripcion"] = descripcion
                # La siguiente línea es "REFERENCIA - MARCA" — guardamos la línea completa como referencia
                ref_info["referencia"]  = siguiente
                if log_fn:
                    log_fn(f"[DEBUG] Par desc+ref: desc='{descripcion}' | ref='{siguiente}'")
                referencias.append(ref_info)
                i += 2  # consumir ambas líneas
            else:
                # Línea simple: "REFERENCIA - DESCRIPCION"
                # Usamos ' - ' para no romper referencias con guión (ej: AXT-11319)
                if " - " in texto:
                    partes = texto.split(" - ", 1)
                    ref_info["referencia"]  = partes[0].strip()
                    ref_info["descripcion"] = partes[1].strip()
                elif "-" in texto:
                    # fallback por si no hay espacios alrededor del guión
                    partes = texto.split("-", 1)
                    ref_info["referencia"]  = partes[0].strip()
                    ref_info["descripcion"] = partes[1].strip()
                else:
                    ref_info["referencia"] = texto

                if log_fn:
                    log_fn(f"[DEBUG] Referencia simple: '{ref_info['referencia']}' | desc='{ref_info['descripcion']}'")
                referencias.append(ref_info)
                i += 1
        
        # Guardar todas las referencias para este código
        resultado[codigo] = {
            "homologado": "NO" if tiene_no_homologada else "SÍ",
            "referencias": referencias,
            "total_referencias": len(referencias)
        }
        
        if log_fn:
            log_fn(f"[DEBUG] Código {codigo}: {len(referencias)} referencias, no_homologada={tiene_no_homologada}")

def extraer_homologacion(driver, session, lista_id, log_fn):
    """Navega a /oferta/list/{lista_id}, encuentra el link a paso_3 con el oferta_id real,
    luego extrae homologación de la tabla HTML.
    Retorna dict: {codigo_item: {'homologado': 'SÍ'/'NO', 'referencia': '...'}} """
    resultado = {}
    if not lista_id:
        return resultado
    try:
        # Paso 1: ir a la lista de ofertas para encontrar el oferta_id real
        url_list = f"{BASE_URL}/supplier/oferta/list/{lista_id}"
        driver.get(url_list)
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(3)
        soup_list = BeautifulSoup(driver.page_source, "html.parser")

        # Buscar link "Rellenar oferta desde el portal" (paso_3) o "Editar precios" (paso_2 -> paso_3)
        oferta_real_id = None
        link_paso3 = soup_list.find("a", href=re.compile(r"crear_oferta_paso_3/"))
        link_paso2 = soup_list.find("a", href=re.compile(r"crear_oferta_paso_2/"))

        if link_paso3:
            m = re.search(r"crear_oferta_paso_3/([0-9]+)", link_paso3["href"])
            if m:
                oferta_real_id = m.group(1)
        elif link_paso2:
            m = re.search(r"crear_oferta_paso_2/([0-9]+)", link_paso2["href"])
            if m:
                oferta_real_id = m.group(1)

        if not oferta_real_id:
            log_fn(f"    ⚠ No se encontró link a paso_3 en list/{lista_id}")
            return resultado

        log_fn(f"    → oferta_real_id={oferta_real_id}")

        # Paso 2: ir a paso_3 (tiene la tabla con homologación)
        # Si paso_3 no tiene tabla, intentar paso_2 como fallback
        for paso in ["paso_3", "paso_2"]:
            url_paso = f"{BASE_URL}/supplier/oferta/crear_oferta_{paso}/{oferta_real_id}"
            driver.get(url_paso)
            WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(7)

            soup_paso = BeautifulSoup(driver.page_source, "html.parser")
            tabla = soup_paso.find("table")

            if tabla and tabla.find("td", class_="columna-codigo"):
                _parsear_tabla_homologacion(tabla, resultado, log_fn)
                log_fn(f"    ✓ Homologación extraída ({paso}): {len(resultado)} ítems")
                break
            else:
                url_actual = driver.current_url
                log_fn(f"    ⚠ Sin tabla en {paso}/{oferta_real_id} - URL actual: {url_actual}")
                # Guardar HTML para diagnóstico
                try:
                    ruta_diag = os.path.join(CARPETA, f"diag_{paso}_{oferta_real_id}.html")
                    with open(ruta_diag, "w", encoding="utf-8") as fd:
                        fd.write(driver.page_source)
                except Exception:
                    pass

    except Exception as e:
        log_fn(f"    ⚠ Error extrayendo homologación: {e}")
    return resultado

def extraer_datos_oferta(driver, session, proceso_id, log_fn):
    url  = f"{BASE_URL}/supplier/proceso_negociacion/oferta/{proceso_id}"
    driver.get(url)
    WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(3)

    html = driver.page_source
    soup = BeautifulSoup(html, "html.parser")
    datos = {}

    # NUEVA ESTRUCTURA Riopaila - Eliminado div.proceso-detalle-cabecera
    # Ahora el número de proceso está en h1
    h1 = soup.find("h1")
    if h1:
        datos["Número de proceso"] = h1.get_text(strip=True)
        log_fn(f"    ✓ Número de proceso (h1): '{datos['Número de proceso'][:50]}'")
    else:
        log_fn(f"    ✗ No se encontró h1 con número de proceso")

    # Buscar código del proceso - ahora está en un elemento con id="codigo-proceso"
    codigo_elem = soup.find("strong", id="codigo-proceso")
    if codigo_elem:
        datos["Código del proceso"] = codigo_elem.get_text(strip=True)
        log_fn(f"    ✓ Código del proceso (strong#codigo-proceso): '{datos['Código del proceso']}'")
    else:
        # Fallback: buscar en el texto
        codigo_match = re.search(r'C[oó]digo\s*[:\-]?\s*([\d\-]+)', html, re.IGNORECASE)
        if codigo_match:
            datos["Código del proceso"] = codigo_match.group(1).strip()
            log_fn(f"    ✓ Código del proceso (regex): '{datos['Código del proceso']}'")
        else:
            log_fn(f"    ✗ No se encontró código del proceso")

    # Buscar comprador en la estructura li/span (misma que las fechas)
    comprador_encontrado = False
    for li in soup.find_all("li"):
        spans = li.find_all("span")
        if len(spans) >= 2:
            label = spans[0].get_text(strip=True)
            if "comprador" in label.lower():
                datos["Comprador"] = spans[1].get_text(strip=True)
                log_fn(f"    ✓ Comprador (li/span): '{datos['Comprador'][:40]}'")
                comprador_encontrado = True
                break
    
    if not comprador_encontrado:
        # Fallback: buscar en texto
        comprador_match = re.search(r'(?:Comprador|Contacto)[:\s]+([^<>\n]{5,50})', html, re.IGNORECASE)
        if comprador_match:
            datos["Comprador"] = comprador_match.group(1).strip()
            log_fn(f"    ✓ Comprador (regex): '{datos['Comprador'][:40]}'")

    # NUEVA ESTRUCTURA: Los datos ahora están en elementos li con dos span
    # (label y valor) en lugar de paneles-mini
    log_fn(f"    Buscando datos en estructura li/span...")
    lis = soup.find_all("li")
    for li in lis:
        spans = li.find_all("span")
        if len(spans) >= 2:
            label = spans[0].get_text(strip=True)
            value = spans[1].get_text(strip=True)
            if label and value:
                datos[label] = value
                log_fn(f"      ✓ {label}: {value[:30]}")

    # Mapeo de nombres para compatibilidad con el Excel
    mapa = {
        "Fecha de lanzamiento":  "Fecha de lanzamiento",
        "Fecha límite oferta":   "Fecha límite de oferta",
        "Fecha inicio de suministro": "Inicio de suministros",
        "Fecha fin de suministro": "Fecha fin de suministros",
    }
    for k_html, k_excel in mapa.items():
        if k_html in datos and k_excel != k_html:
            datos[k_excel] = datos.pop(k_html)

    for k in list(datos.keys()):
        if isinstance(datos[k], str):
            val = re.sub(r'\([\d]+\s*d[íi]a\(s\)[^)]*\)', '', datos[k])
            datos[k] = ' '.join(val.split()).strip()

    for campo in ["Estado del proceso", "Moneda de cotización"]:
        if campo not in datos:
            datos[campo] = ""

    # ID interno de oferta (para paso_3)
    oferta_id = None
    m_of = re.search(r'/supplier/oferta/list/([0-9]+)', html)
    if not m_of:
        m_of = re.search(r'crear_oferta_paso_[23]/([0-9]+)', html)
    if m_of:
        oferta_id = m_of.group(1)

    # Items
    items = []
    match_items = re.search(r'items_json/([^/]+)/([^/]+)/', html)
    if match_items:
        cod_proceso = match_items.group(1)
        grupo       = match_items.group(2)
        url_items   = f"{BASE_URL}/supplier/proceso_negociacion/oferta/items_json/{cod_proceso}/{grupo}/"
        for c in driver.get_cookies():
            session.cookies.set(c["name"], c["value"], domain="rioaliados.avanti-lean.com")
        hdrs = {"X-Requested-With": "XMLHttpRequest",
                "Referer": url, "Accept": "application/json, */*"}
        resp_items = session.get(url_items, headers=hdrs, timeout=15)
        if resp_items.status_code == 200 and resp_items.text.strip():
            try:
                items_data = resp_items.json()
                lista = items_data if isinstance(items_data, list) else items_data.get("data", [])
                for it in lista:
                    cantidad = it.get("cantidad", "")
                    # Formatear cantidad: quitar decimales innecesarios
                    if cantidad:
                        try:
                            cantidad_num = float(str(cantidad).replace(',', ''))
                            cantidad = str(int(cantidad_num)) if cantidad_num == int(cantidad_num) else str(cantidad_num)
                        except:
                            pass
                    items.append({
                        "Código del ítem":      it.get("codigo", ""),
                        "Descripción del ítem": it.get("descripcion", ""),
                        "Organización":         it.get("organizacion", ""),
                        "Cantidad":             cantidad,
                        "Unidad de medida":     it.get("unidad", it.get("uom", "")),
                    })
            except: pass

        if not items:
            # Cambiar paginación a "Todos" antes de leer filas del AG Grid
            try:
                driver.execute_script("""
                    var sel = document.getElementById('id_paginacion');
                    if (sel) {
                        sel.value = '-1';
                        sel.dispatchEvent(new Event('change', {bubbles: true}));
                    }
                    // Intentar también via selector de página del grid de ítems
                    var pageSelects = document.querySelectorAll('select[name*="page"], select[name*="pag"]');
                    pageSelects.forEach(function(s) {
                        var maxOpt = Array.from(s.options).find(o => o.value === '-1' || o.text.toLowerCase().includes('todos') || o.text.toLowerCase().includes('all'));
                        if (maxOpt) { s.value = maxOpt.value; s.dispatchEvent(new Event('change', {bubbles: true})); }
                    });
                """)
                time.sleep(4)
            except Exception:
                pass
            soup_ag = BeautifulSoup(driver.page_source, "html.parser")
            filas_ag = soup_ag.select(".ag-row")
            for fila in filas_ag:
                celdas = fila.select(".ag-cell")
                if len(celdas) >= 2:
                    cantidad = celdas[3].get_text(strip=True) if len(celdas) > 3 else ""
                    # Formatear cantidad: quitar decimales innecesarios
                    if cantidad:
                        try:
                            cantidad_num = float(str(cantidad).replace(',', ''))
                            cantidad = str(int(cantidad_num)) if cantidad_num == int(cantidad_num) else str(cantidad_num)
                        except:
                            pass
                    items.append({
                        "Código del ítem":      celdas[0].get_text(strip=True) if len(celdas) > 0 else "",
                        "Descripción del ítem": celdas[1].get_text(strip=True) if len(celdas) > 1 else "",
                        "Organización":         celdas[2].get_text(strip=True) if len(celdas) > 2 else "",
                        "Cantidad":             cantidad,
                        "Unidad de medida":     "",
                    })

    # Homologación desde paso_3
    homolog_map = {}
    if oferta_id:
        log_fn(f"    → Extrayendo homologación (oferta_id={oferta_id})...")
        homolog_map = extraer_homologacion(driver, session, oferta_id, log_fn)
    else:
        log_fn(f"    ⚠ No se encontró oferta_id para homologación")

    # Agregar datos de homologación a cada ítem
    for item in items:
        cod = item.get("Código del ítem", "")
        info_h = homolog_map.get(cod, {})
        item["¿Homologado?"]  = info_h.get("homologado", "")
        item["Referencias homologación"] = info_h.get("referencias", [])

    log_fn(f"  ✓ Proceso {datos.get('Número de proceso','?')} | Código: {datos.get('Código del proceso','')} | Ítems: {len(items)}")
    return datos, items

def borde_fino():
    return Border(left=Side(style='thin'), right=Side(style='thin'),
                  top=Side(style='thin'),  bottom=Side(style='thin'))

def borde_medio():
    return Border(left=Side(style='medium'), right=Side(style='medium'),
                  top=Side(style='medium'),  bottom=Side(style='medium'))

def generar_excel(todos_procesos, ruta):
    from datetime import datetime
    wb  = openpyxl.Workbook()
    ws  = wb.active
    ws.title = "SOLICITUD"

    # ── Paleta de colores del ejemplo ─────────────────────────────────────────
    AZUL_CABECERA  = "FF1F3864"   # azul oscuro títulos
    AZUL_COL       = "FF9BC2E6"   # azul claro encabezados columna
    GRIS_IMPAR     = "FFF2F2F2"   # fila impar
    NEGRO          = "FF000000"
    BLANCO         = "FFFFFFFF"

    hoy = datetime.now()
    fecha_sol = hoy.strftime("%-d/%-m/%Y") if os.name != 'nt' else hoy.strftime("%#d/%#m/%Y")

    # ── FILA 1: Título principal ───────────────────────────────────────────────
    ws.merge_cells("B1:J1")
    c = ws["B1"]
    c.value     = f"SOLICITUD RÍO PAILA  {hoy.strftime('%d/%m/%Y')}"
    c.font      = Font(bold=True, size=12, color=BLANCO)
    c.fill      = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 24

    # ── FILA 2: Fechas ────────────────────────────────────────────────────────
    ws.merge_cells("B2:J2")
    c = ws["B2"]
    c.value     = f"FECHA DE SOLICITUD: {fecha_sol}"
    c.font      = Font(size=10)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 22

    # ── FILA 3: Encabezados de columna ────────────────────────────────────────
    # Columnas fijas: A=No Item, B=CÓDIGO SOLICITUD, C=NOMBRE PROCESO,
    #                 D=CÓDIGO, E=COMPRADOR, F=DESCRIPCIÓN (con refs embebidas),
    #                 G=(vacía), H=CANTIDAD, I=ORGANIZACIÓN, J=¿HOMOLOGADO?
    headers = {
        "A": "No Item",
        "B": "CÓDIGO\nSOLICITUD",
        "C": "NOMBRE PROCESO",
        "D": "CÓDIGO",
        "E": "COMPRADOR",
        "F": "DESCRIPCIÓN",
        "G": "",
        "H": "CANTIDAD",
        "I": "ORGANIZACIÓN",
        "J": "¿HOMOLOGADO?",
    }
    for col_letra, titulo in headers.items():
        c = ws[f"{col_letra}3"]
        c.value     = titulo
        c.font      = Font(bold=True, size=9, color=NEGRO)
        c.fill      = PatternFill("solid", fgColor="9BC2E6")
        c.alignment = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)
        c.border    = borde_fino()
    ws.row_dimensions[3].height = 40

    # ── ANCHOS DE COLUMNA ───────────────────────────────────────────────────────
    ws.column_dimensions["A"].width = 7
    ws.column_dimensions["B"].width = 13
    ws.column_dimensions["C"].width = 24
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 20
    ws.column_dimensions["F"].width = 42
    ws.column_dimensions["G"].width = 5
    ws.column_dimensions["H"].width = 10
    ws.column_dimensions["I"].width = 25
    ws.column_dimensions["J"].width = 14
    
    # ── FILAS DE DATOS: una sub-fila por referencia ──────────────────────────
    fila = 4
    no_item = 1

    for datos, items in todos_procesos:
        codigo_sol  = datos.get("Código del proceso", "")
        nombre_proc = datos.get("Número de proceso", "")
        comprador   = datos.get("Comprador", "")

        if not items:
            # Sin ítems: igual poner una fila con la info del proceso
            items = [{"Código del ítem": "", "Descripción del ítem": "",
                      "Organización": "", "Cantidad": "", "Unidad de medida": ""}]

        for item in items:
            color_fondo = "FFFFFFFF" if no_item % 2 != 0 else "FFF2F2F2"
            fill = PatternFill("solid", fgColor=color_fondo)

            homologado        = item.get("¿Homologado?", "")
            refs_homologacion = item.get("Referencias homologación", [])
            desc_item         = item.get("Descripción del ítem", "")

            # Si no hay referencias, generar una sola fila con la descripción del ítem
            if not refs_homologacion:
                refs_homologacion = [{"referencia": "", "descripcion": ""}]

            fila_inicio_item = fila  # primera fila de este ítem

            for j, ref_info in enumerate(refs_homologacion):
                desc_hom   = ref_info.get("descripcion", "")
                referencia = ref_info.get("referencia", "")

                # Columna F: descripción de la homologación (o del ítem si no hay)
                desc_base = desc_hom if desc_hom else desc_item

                # Si hay referencia, mostrarla en segunda línea con ":" como prefijo
                if referencia:
                    desc_celda = f"{desc_base}\n:{referencia}"
                else:
                    desc_celda = desc_base

                vals = {
                    "A": no_item if j == 0 else "",
                    "B": codigo_sol,
                    "C": nombre_proc,
                    "D": item.get("Código del ítem", ""),
                    "E": comprador,
                    "F": desc_celda,
                    "G": "",
                    "H": item.get("Cantidad", ""),
                    "I": item.get("Organización", ""),
                    "J": homologado,
                }

                for col_letra, valor in vals.items():
                    c = ws[f"{col_letra}{fila}"]
                    c.value     = valor
                    c.fill      = fill
                    c.border    = borde_fino()
                    c.alignment = Alignment(horizontal="left", vertical="center",
                                            wrap_text=True)
                    if col_letra == "A":
                        c.alignment = Alignment(horizontal="center", vertical="center")
                    if col_letra == "H":
                        c.alignment = Alignment(horizontal="center", vertical="center")
                    if col_letra == "J":
                        c.alignment = Alignment(horizontal="center", vertical="center")
                        if homologado == "NO":
                            c.font = Font(bold=True, color="FF0000")
                        elif homologado == "SÍ":
                            c.font = Font(bold=True, color="007030")

                ws.row_dimensions[fila].height = 30
                fila += 1

            # Fusionar columna A en todas las sub-filas del ítem
            fila_fin_item = fila - 1
            if fila_fin_item > fila_inicio_item:
                ws.merge_cells(f"A{fila_inicio_item}:A{fila_fin_item}")
                c = ws[f"A{fila_inicio_item}"]
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.fill      = fill
                c.border    = borde_fino()

            no_item += 1

    # ── Congelar desde B4 (igual al ejemplo) ─────────────────────────────────
    ws.freeze_panes = "A4"

    wb.save(ruta)

def _fuente_sistema(tam: int, bold: bool = False):
    """Carga una fuente del sistema Windows"""
    rutas = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for r in rutas:
        if os.path.exists(r):
            try:
                from PIL import ImageFont
                return ImageFont.truetype(r, tam)
            except OSError:
                pass
    from PIL import ImageFont
    return ImageFont.load_default()


def crear_indicador_3d_img(texto: str, apunta: str = "abajo", bg_fondo: str = "#F5F5F5") -> Image.Image:
    """Dibuja un badge 3D moderno con sombra, bisel brillante y dedito 3D señalando."""
    s = 2
    f_txt = _fuente_sistema(14 * s, bold=True)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bbox = tmp.textbbox((0, 0), texto, font=f_txt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    pad_x = 18 * s
    hand_area = 44 * s
    pill_w = hand_area + tw + pad_x * 2
    pill_h = 46 * s
    margen = 12 * s
    w = pill_w + margen * 2
    h = pill_h + margen * 2

    bg_hex = bg_fondo.lstrip("#")
    fondo_rgb = tuple(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))
    lienzo = Image.new("RGBA", (w, h), (*fondo_rgb, 255))

    sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sombra)
    sd.rounded_rectangle(
        [margen, margen + 5 * s, margen + pill_w, margen + pill_h + 5 * s],
        radius=23 * s,
        fill=(15, 23, 42, 110),
    )
    sombra = sombra.filter(ImageFilter.GaussianBlur(radius=5 * s))
    lienzo = Image.alpha_composite(lienzo, sombra)

    pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    grad = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    c_top, c_bot = (37, 99, 235), (29, 78, 216)
    for y in range(pill_h):
        t = y / max(pill_h - 1, 1)
        r = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
        g = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
        b = int(c_top[2] + (c_bot[2] - c_top[2]) * t)
        gd.line([(0, y), (pill_w, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (pill_w, pill_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=23 * s, fill=255)
    pill.paste(grad, (0, 0), mask)

    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle([1, 1, pill_w - 2, pill_h - 2], radius=23 * s, outline=(147, 197, 253, 210), width=2)
    pd.arc([4, 2, pill_w - 5, pill_h // 2], start=190, end=350, fill=(255, 255, 255, 110), width=2)

    hx = 18 * s
    hy = pill_h // 2
    pd.ellipse([hx - 10 * s, hy - 15 * s, hx + 20 * s, hy + 15 * s],
               fill=(250, 204, 21, 255), outline=(254, 240, 138, 255), width=2)
    pd.ellipse([hx - 6 * s, hy - 12 * s, hx + 8 * s, hy - 2 * s], fill=(254, 249, 195, 180))

    cx = hx + 5 * s
    if apunta == "arriba":
        pd.rounded_rectangle([cx - 6 * s, hy - 2 * s, cx + 6 * s, hy + 9 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
        pd.rounded_rectangle([cx - 3 * s, hy - 12 * s, cx + 3 * s, hy + 2 * s], radius=3 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
    else:
        pd.rounded_rectangle([cx - 6 * s, hy - 9 * s, cx + 6 * s, hy + 2 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
        pd.rounded_rectangle([cx - 3 * s, hy - 2 * s, cx + 3 * s, hy + 12 * s], radius=3 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)

    tx = hand_area + pad_x // 2
    ty = (pill_h - th) // 2 - 2 * s
    pd.text((tx + 1, ty + 2), texto, font=f_txt, fill=(15, 23, 42, 120))
    pd.text((tx, ty), texto, font=f_txt, fill=(255, 255, 255, 255))

    lienzo.paste(pill, (margen, margen), pill)
    return lienzo.resize((w // s, h // s), Image.LANCZOS).convert("RGB")


# ── INTERFAZ GRÁFICA ───────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.riopaila")
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.title("Descarga Riopaila")
        self.geometry("900x750")
        self.configure(bg="#F5F5F5")
        self.resizable(True, True)
        
        # Establecer icono propio de Riopaila ('R')
        try:
            icon_path = os.path.join(ASSETS_DIR, "icono_riopaila.ico")
            if not os.path.exists(icon_path):
                icon_path = os.path.join(ASSETS_DIR, "dddddd.ico")
            self.iconbitmap(default=icon_path)
            icon_photo = ImageTk.PhotoImage(Image.open(icon_path).resize((64, 64), Image.LANCZOS))
            self._app_icon = icon_photo
            self.iconphoto(True, icon_photo)
        except Exception:
            pass
        
        # Variables para el reloj
        self.start_time = None
        self.elapsed_time = 0
        self.clock_running = False

        self.entradas_proceso = []

        # Variables de credenciales (sin valores hardcodeados)
        self.rio_usuario   = tk.StringVar()
        self.rio_password  = tk.StringVar()
        self.crm_username  = tk.StringVar()
        self.crm_password  = tk.StringVar()
        self.crm_secret_id = tk.StringVar()
        self.crm_api_key   = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        # ── Canvas principal con scrollbar vertical ───────────────────────────
        outer = tk.Frame(self, bg="#F5F5F5")
        outer.pack(fill="both", expand=True)

        vbar = tk.Scrollbar(outer, orient="vertical")
        vbar.pack(side="right", fill="y")

        self.canvas = tk.Canvas(outer, bg="#F5F5F5", bd=0, highlightthickness=0,
                                yscrollcommand=vbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        vbar.config(command=self.canvas.yview)

        # Frame interior que vive dentro del canvas
        self.inner = tk.Frame(self.canvas, bg="#F5F5F5")
        self._canvas_win = self.canvas.create_window((0, 0), window=self.inner,
                                                      anchor="nw")

        # Ajustar ancho del inner al canvas cuando se redimensiona
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.inner.bind("<Configure>", self._on_inner_resize)

        # Scroll con rueda del ratón
        self.canvas.bind_all("<MouseWheel>",
                             lambda e: self.canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._build_inner()

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self._canvas_win, width=event.width)

    def _on_inner_resize(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _build_inner(self):
        p = self.inner   # padre de todos los widgets

        # ── Header con logo y reloj ────────────────────────────────────────────────────────
        frame_title = tk.Frame(p, bg="white", bd=0, height=60)
        frame_title.pack(fill="x", pady=0, padx=0)
        frame_title.pack_propagate(False)
        
        # Logo AGROPARTS
        try:
            logo_path = os.path.join(ASSETS_DIR, "dddddd.PNG")
            logo_img = Image.open(logo_path)
            logo_img = logo_img.resize((40, 40), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_img)
            tk.Label(frame_title, image=self.logo_photo, bg="white"
                    ).pack(side="left", padx=(25, 10), pady=10)
        except Exception as e:
            # Fallback: círculo azul si no se encuentra el logo
            logo_canvas = tk.Canvas(frame_title, width=30, height=30, bg="white", highlightthickness=0)
            logo_canvas.pack(side="left", padx=(25, 10), pady=15)
            logo_canvas.create_oval(5, 5, 25, 25, fill="#1F3864", outline="")
        
        # Título
        tk.Label(frame_title, text="Descarga Riopaila",
                 font=("Segoe UI", 16, "bold"), bg="white", fg="#1F3864"
                 ).pack(side="left", padx=5, pady=15)
        
        # Botón de ayuda (instructivo interactivo 3D)
        if BASE_DIR not in sys.path:
            sys.path.insert(0, BASE_DIR)
        from ayuda_riopaila import GuiaRiopaila
        self.guia = GuiaRiopaila(self)
        self.btn_ayuda = tk.Button(
            frame_title, text="?  Ayuda", font=("Segoe UI", 9, "bold"), fg="#FFFFFF", bg="#1F3864",
            activebackground="#2C4F7C", activeforeground="#FFFFFF", relief="flat",
            cursor="hand2", padx=12, pady=6, command=self.guia.alternar,
        )
        self.btn_ayuda.pack(side="right", padx=(8, 15))
        
        # Botón de actualización
        self.btn_actualizar = tk.Button(
            frame_title, text="🔄", font=("Segoe UI", 11), fg="#FFFFFF", bg="#1F3864",
            activebackground="#2C4F7C", activeforeground="#FFFFFF", relief="flat",
            cursor="hand2", padx=8, pady=6, command=self.verificar_actualizacion,
        )
        self.btn_actualizar.pack(side="right", padx=(8, 0))
        
        # Reloj
        self.clock_label = tk.Label(frame_title, text="00:00:00",
                                   font=("Segoe UI", 12), 
                                   bg="white", fg="#1F3864")
        self.clock_label.pack(side="right", padx=10, pady=15)
        
        # ── Contenedor de credenciales (dos columnas) ─────────────────────────────────────────────
        self.frame_creds = tk.Frame(p, bg="#F5F5F5")
        frame_creds = self.frame_creds
        frame_creds.pack(padx=40, pady=(20, 10), fill="x")
        
        # Columna izquierda: Credenciales Riopaila
        self.frame_credenciales_riopaila = tk.LabelFrame(frame_creds, text="CREDENCIALES RIOPAILA",
                                  font=("Segoe UI", 9, "bold"),
                                  bg="white", fg="#333333",
                                  relief="solid", bd=1, padx=15, pady=10)
        self.frame_credenciales_riopaila.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(self.frame_credenciales_riopaila, text="Usuario", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=0, column=0, sticky="w", pady=(5, 2))
        tk.Entry(self.frame_credenciales_riopaila, textvariable=self.rio_usuario, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30
                 ).grid(row=1, column=0, sticky="ew", pady=(0, 10))

        tk.Label(self.frame_credenciales_riopaila, text="Contraseña", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=2, column=0, sticky="w", pady=(0, 2))
        tk.Entry(self.frame_credenciales_riopaila, textvariable=self.rio_password, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30, show="●"
                 ).grid(row=3, column=0, sticky="ew", pady=(0, 5))
        self.frame_credenciales_riopaila.columnconfigure(0, weight=1)

        # Columna derecha: Credenciales SIESA CRM
        frame_crm = tk.LabelFrame(frame_creds, text="CREDENCIALES SIESA CRM",
                                  font=("Segoe UI", 9, "bold"),
                                  bg="white", fg="#333333",
                                  relief="solid", bd=1, padx=15, pady=10)
        frame_crm.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(frame_crm, text="Usuario", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=0, column=0, sticky="w", pady=(5, 2))
        tk.Entry(frame_crm, textvariable=self.crm_username, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30
                 ).grid(row=1, column=0, sticky="ew", pady=(0, 10))

        tk.Label(frame_crm, text="Contraseña", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=2, column=0, sticky="w", pady=(0, 2))
        tk.Entry(frame_crm, textvariable=self.crm_password, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30, show="●"
                 ).grid(row=3, column=0, sticky="ew", pady=(0, 10))

        tk.Label(frame_crm, text="Secret ID", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=4, column=0, sticky="w", pady=(0, 2))
        tk.Entry(frame_crm, textvariable=self.crm_secret_id, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30
                 ).grid(row=5, column=0, sticky="ew", pady=(0, 10))

        tk.Label(frame_crm, text="API key", font=("Segoe UI", 9),
                 bg="white", fg="#666666").grid(row=6, column=0, sticky="w", pady=(0, 2))
        tk.Entry(frame_crm, textvariable=self.crm_api_key, font=("Segoe UI", 9),
                 bg="#F9F9F9", relief="solid", bd=1, width=30, show="●"
                 ).grid(row=7, column=0, sticky="ew", pady=(0, 5))
        frame_crm.columnconfigure(0, weight=1)
        
        # Configurar columnas del grid
        frame_creds.columnconfigure(0, weight=1)
        frame_creds.columnconfigure(1, weight=1)

        # ── Contenedor principal de dos columnas ──────────────────────────────────
        frame_dos_columnas = tk.Frame(p, bg="#F5F5F5")
        frame_dos_columnas.pack(padx=40, pady=(10, 10), fill="both", expand=True)
        frame_dos_columnas.columnconfigure(0, weight=1)
        frame_dos_columnas.columnconfigure(1, weight=1)
        
        # ── COLUMNA IZQUIERDA: Números de proceso ──────────────────────────────
        self.frame_procesos = tk.Frame(frame_dos_columnas, bg="white", bd=0, relief="solid")
        self.frame_procesos.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Header azul
        header_procesos = tk.Frame(self.frame_procesos, bg="#1F3864", height=40)
        header_procesos.pack(fill="x")
        header_procesos.pack_propagate(False)
        
        tk.Label(header_procesos, text="📋  Números de proceso a exportar",
                 font=("Segoe UI", 10, "bold"), bg="#1F3864", fg="white"
                 ).pack(side="left", padx=15, pady=10)

        # Contenido de procesos
        contenido_procesos = tk.Frame(self.frame_procesos, bg="white")
        contenido_procesos.pack(fill="both", expand=True, padx=15, pady=15)

        # Frame para las filas de entrada
        self.frame_filas = tk.Frame(contenido_procesos, bg="white")
        self.frame_filas.pack(fill="x")

        # Agregar 5 filas iniciales
        for _ in range(5):
            self._agregar_fila()

        # Info box azul claro
        info_box = tk.Frame(contenido_procesos, bg="#E3F2FD", relief="solid", bd=1)
        info_box.pack(fill="x", pady=(10, 15))
        
        tk.Label(info_box, text="ℹ️", font=("Segoe UI", 12), bg="#E3F2FD", fg="#1976D2"
                ).pack(side="left", padx=(10, 5), pady=10)
        
        info_text = tk.Label(info_box, 
                            text="Ingrese uno o varios\nnúmeros de proceso.\n\nPuede agregar, eliminar\no definir la cantidad de\nfilas según se requiera.",
                            font=("Segoe UI", 8), bg="#E3F2FD", fg="#333333", justify="left")
        info_text.pack(side="left", padx=(0, 10), pady=10)

        # Control de filas con spinner
        frame_control_filas = tk.Frame(contenido_procesos, bg="white")
        frame_control_filas.pack(fill="x", pady=(10, 10))
        
        tk.Label(frame_control_filas, text="Filas:", font=("Segoe UI", 9, "bold"),
                bg="white", fg="#333333").pack(side="left", padx=(0, 10))
        
        # Spinner para cantidad de filas
        self.spinbox_filas = tk.Spinbox(frame_control_filas, from_=1, to=50, width=5,
                                       font=("Segoe UI", 9), relief="solid", bd=1,
                                       command=self._ajustar_cantidad_filas)
        self.spinbox_filas.delete(0, tk.END)
        self.spinbox_filas.insert(0, "5")
        # Eventos para cuando el usuario escribe o presiona Enter
        self.spinbox_filas.bind('<Return>', lambda e: self._ajustar_cantidad_filas())
        self.spinbox_filas.bind('<FocusOut>', lambda e: self._ajustar_cantidad_filas())
        self.spinbox_filas.bind('<KP_Enter>', lambda e: self._ajustar_cantidad_filas())
        self.spinbox_filas.pack(side="left", padx=(0, 10))
        
        # Botones de gestión
        tk.Button(frame_control_filas, text="➕ Agregar", font=("Segoe UI", 8, "bold"),
                 command=self._ajustar_cantidad_filas,
                 bg="#1976D2", fg="white", relief="flat", bd=0, padx=12, pady=5, cursor="hand2"
                 ).pack(side="left", padx=(0, 5))

        tk.Button(frame_control_filas, text="➖ Eliminar", font=("Segoe UI", 8, "bold"),
                 command=self._quitar_fila,
                 bg="#D32F2F", fg="white", relief="flat", bd=0, padx=12, pady=5, cursor="hand2"
                 ).pack(side="left", padx=(0, 5))

        # ── COLUMNA DERECHA: Log Riopaila ──────────────────────────────────────────
        self.frame_log_container = tk.Frame(frame_dos_columnas, bg="white", bd=0, relief="solid")
        frame_log_container = self.frame_log_container
        frame_log_container.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        # Header azul
        header_log = tk.Frame(frame_log_container, bg="#1F3864", height=40)
        header_log.pack(fill="x")
        header_log.pack_propagate(False)
        
        tk.Label(header_log, text="📋  Log Riopaila",
                 font=("Segoe UI", 10, "bold"), bg="#1F3864", fg="white"
                 ).pack(side="left", padx=15, pady=10)
        
        # Log con scroll
        self.log = scrolledtext.ScrolledText(frame_log_container, font=("Consolas", 8),
                                             bg="white", fg="#333333",
                                             insertbackground="#1F3864",
                                             relief="flat", bd=0, state="disabled", wrap="word")
        self.log.pack(padx=0, pady=0, fill="both", expand=True)

        # ── Historial de Descargas (ancho completo) ────────────────────────────────
        self.frame_historial = tk.Frame(p, bg="white", bd=0, relief="solid")
        self.frame_history = self.frame_historial
        self.frame_historial.pack(padx=40, pady=(10, 15), fill="x")
        
        # Header azul con ícono de check
        header_hist = tk.Frame(self.frame_historial, bg="#1F3864", height=40)
        header_hist.pack(fill="x")
        header_hist.pack_propagate(False)
        
        tk.Label(header_hist, text="✅  Historial de descargas",
                 font=("Segoe UI", 10, "bold"), bg="#1F3864", fg="white"
                 ).pack(side="left", padx=15, pady=10)
        
        # Frame para la lista de historial
        self.history_frame = tk.Frame(self.frame_historial, bg="white")
        self.history_frame.pack(padx=15, pady=15, fill="x")
        
        # Cargar historial existente
        self._load_history()

        # ── Opción: exportar todos ────────────────────────────────────────────
        self.var_todos = tk.BooleanVar(value=False)
        tk.Checkbutton(p,
                       text="☑ Exportar todos los procesos disponibles",
                       variable=self.var_todos, font=("Segoe UI", 9),
                       bg="#F5F5F5", fg="#666666", selectcolor="white",
                       activebackground="#F5F5F5", activeforeground="#333333",
                       command=self._toggle_todos
                       ).pack(anchor="w", padx=40, pady=(5, 10))

        # ── Botones de acción (ancho completo) ────────────────────────────────────
        frame_botones = tk.Frame(p, bg="#F5F5F5")
        frame_botones.pack(padx=40, pady=(15, 20), fill="x")
        
        # Botón exportar a Excel (azul, lado izquierdo)
        self.btn_exportar = tk.Button(frame_botones, text="⬇  Exportar a Excel",
                                      font=("Segoe UI", 11, "bold"),
                                      command=self._iniciar_exportacion,
                                      bg="#1F3864", fg="white", bd=0,
                                      padx=40, pady=15, cursor="hand2", relief="flat")
        self.btn_exportar.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Botón crear oportunidad en CRM (blanco con borde, lado derecho)
        self.btn_crm = tk.Button(frame_botones, text="🔗  Crear oportunidad en CRM",
                                font=("Segoe UI", 11, "bold"),
                                command=self._iniciar_crm_integration,
                                bg="white", fg="#1F3864", relief="solid", bd=2,
                                padx=40, pady=15, state="disabled", cursor="hand2",
                                highlightbackground="#1F3864", highlightthickness=2)
        self.btn_crm.pack(side="left", fill="x", expand=True, padx=(10, 0))

        # Variable para guardar datos de la última descarga
        self.ultima_descarga_datos = None
        self.ultima_descarga_ruta = None

        # Barra de progreso (oculta por defecto)
        self.progreso = ttk.Progressbar(p, mode="indeterminate")
        self.progreso.pack(padx=40, fill="x", pady=(10, 20))
        self.progreso.pack_forget()  # Ocultar inicialmente

        if self.guia.mostrar_inicio.get():
            self.after(200, self.guia.iniciar)

    def _agregar_fila(self):
        """Agregar una fila de entrada de proceso"""
        fila = tk.Frame(self.frame_filas, bg="white")
        fila.pack(fill="x", pady=3)

        num = len(self.entradas_proceso) + 1
        tk.Label(fila, text=f"{num}", font=("Segoe UI", 10, "bold"),
                 bg="white", fg="#666666", width=3, anchor="w"
                 ).pack(side="left", padx=(0, 10))

        entry = tk.Entry(fila, font=("Segoe UI", 10),
                        bg="white", fg="#333333", insertbackground="#1F3864",
                        relief="solid", bd=1)
        entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entradas_proceso.append(entry)
        
        # Actualizar spinbox solo si ya existe
        if hasattr(self, 'spinbox_filas'):
            self.spinbox_filas.delete(0, tk.END)
            self.spinbox_filas.insert(0, str(len(self.entradas_proceso)))

    def _quitar_fila(self):
        """Quitar última fila"""
        if len(self.entradas_proceso) > 1:
            entry = self.entradas_proceso.pop()
            entry.master.destroy()
            
            # Actualizar spinbox
            if hasattr(self, 'spinbox_filas'):
                self.spinbox_filas.delete(0, tk.END)
                self.spinbox_filas.insert(0, str(len(self.entradas_proceso)))
            
            # Renumerar
            self._renumerar_filas()
    
    def _toggle_todos(self):
        """Habilitar/deshabilitar entradas cuando se marca 'exportar todos'"""
        estado = "disabled" if self.var_todos.get() else "normal"
        for entry in self.entradas_proceso:
            entry.config(state=estado)
    
    def _ajustar_cantidad_filas(self):
        """Ajustar la cantidad de filas según el spinbox"""
        try:
            cantidad_deseada = int(self.spinbox_filas.get())
            # Validar rango
            if cantidad_deseada < 1:
                cantidad_deseada = 1
                self.spinbox_filas.delete(0, tk.END)
                self.spinbox_filas.insert(0, "1")
            elif cantidad_deseada > 50:
                cantidad_deseada = 50
                self.spinbox_filas.delete(0, tk.END)
                self.spinbox_filas.insert(0, "50")
            
            cantidad_actual = len(self.entradas_proceso)
            
            if cantidad_deseada > cantidad_actual:
                # Agregar las filas que faltan
                filas_a_agregar = cantidad_deseada - cantidad_actual
                for _ in range(filas_a_agregar):
                    fila = tk.Frame(self.frame_filas, bg="white")
                    fila.pack(fill="x", pady=3)
                    num = len(self.entradas_proceso) + 1
                    tk.Label(fila, text=f"{num}", font=("Segoe UI", 10, "bold"),
                             bg="white", fg="#666666", width=3, anchor="w"
                             ).pack(side="left", padx=(0, 10))
                    entry = tk.Entry(fila, font=("Segoe UI", 10),
                                    bg="white", fg="#333333", insertbackground="#1F3864",
                                    relief="solid", bd=1)
                    entry.pack(side="left", fill="x", expand=True, ipady=6)
                    self.entradas_proceso.append(entry)
            elif cantidad_deseada < cantidad_actual:
                # Quitar las filas extras
                filas_a_quitar = cantidad_actual - cantidad_deseada
                for _ in range(filas_a_quitar):
                    if len(self.entradas_proceso) > cantidad_deseada:
                        entry = self.entradas_proceso.pop()
                        entry.master.destroy()
            
            # Renumerar todas las filas para asegurar orden correcto
            self._renumerar_filas()
            
            # Forzar actualización visual
            self.frame_filas.update_idletasks()
            
        except ValueError:
            # Si el usuario escribe algo inválido, restaurar al valor actual
            self.spinbox_filas.delete(0, tk.END)
            self.spinbox_filas.insert(0, str(len(self.entradas_proceso)))
    
    def _renumerar_filas(self):
        """Renumerar todas las filas después de agregar/quitar"""
        for i, entry in enumerate(self.entradas_proceso, 1):
            # Buscar el label de número y actualizarlo
            for widget in entry.master.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(text=str(i))
                    break

    def _limpiar_todo(self):
        """Limpiar todas las entradas"""
        for entry in self.entradas_proceso:
            entry.delete(0, tk.END)
    
    def _toggle_todos(self):
        """Toggle exportar todos"""
        if hasattr(self, 'var_todos'):
            estado = "disabled" if self.var_todos.get() else "normal"
            for entry in self.entradas_proceso:
                entry.config(state=estado)

    def _log(self, msg):
        self.log.config(state="normal")
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.log.config(state="disabled")
        self.update_idletasks()

    def _iniciar_exportacion(self):
        if not self.rio_usuario.get().strip() or not self.rio_password.get().strip():
            messagebox.showerror("Credenciales requeridas",
                                 "Ingresa el usuario y contraseña de Riopaila antes de exportar.")
            return
        self.btn_exportar.config(state="disabled", text="⏳ Procesando...")
        self.progreso.pack(padx=40, fill="x", pady=(10, 20))  # Mostrar progreso
        self.progreso.start(10)
        self.log.config(state="normal")
        self.log.delete("1.0", tk.END)
        self.log.config(state="disabled")
        self._start_clock()  # Iniciar el reloj
        threading.Thread(target=self._exportar, daemon=True).start()

    def _exportar(self):
        try:
            self._log("🔐 Haciendo login...")
            session = login_requests(self.rio_usuario.get(), self.rio_password.get())
            self._log("✓ Login exitoso")

            self._log("🌐 Iniciando Chrome headless...")
            driver = crear_driver_headless()

            try:
                transferir_cookies(session, driver)
                self._log("✓ Sesión transferida a Chrome")

                ids_objetivo = []

                self._log("🔍 Cargando lista de procesos...")
                todos_ids, codigo_map = obtener_todos_ids(driver)
                self._log(f"  Procesos disponibles: {len(todos_ids)}")

                if self.var_todos.get():
                    ids_objetivo = todos_ids
                    self._log(f"✓ Exportando todos: {len(ids_objetivo)} procesos")
                else:
                    numeros = [e.get().strip() for e in self.entradas_proceso if e.get().strip() and e.get().strip() != "Número de proceso"]
                    if not numeros:
                        self._log("⚠ No ingresaste ningún número de proceso.")
                        return

                    self._log(f"🔍 Buscando: {numeros}")
                    ids_objetivo = []
                    no_encontrados = []
                    for num in numeros:
                        # 1. Buscar coincidencia exacta o parcial en el mapa de códigos del grid
                        encontrado = False
                        for cod_grid, rid in codigo_map.items():
                            if num.strip() == cod_grid.strip() or num.strip() in cod_grid:
                                if rid not in ids_objetivo:
                                    ids_objetivo.append(rid)
                                    self._log(f"  ✓ '{num}' → código={cod_grid} (ID={rid})")
                                encontrado = True
                                break
                        
                        # 2. Si no está en el grid, intentar acceso directo por URL
                        if not encontrado:
                            self._log(f"  🔍 '{num}' no está en lista activa, intentando acceso directo...")
                            try:
                                # Intentar URLs comunes para procesos
                                urls_probar = [
                                    f"{BASE_URL}/supplier/proceso_negociacion/oferta/{num}/",
                                    f"{BASE_URL}/supplier/proceso_negociacion/oferta/{num}",
                                    f"{BASE_URL}/supplier/proceso_negociacion/oferta/list/{num}",
                                ]
                                for url in urls_probar:
                                    driver.get(url)
                                    WebDriverWait(driver, 8).until(
                                        EC.presence_of_element_located((By.TAG_NAME, "body")))
                                    time.sleep(2)
                                    
                                    soup = BeautifulSoup(driver.page_source, "html.parser")
                                    cabecera = soup.find("div", class_="proceso-detalle-cabecera")
                                    if cabecera:
                                        h2 = cabecera.find("h2")
                                        sub = cabecera.find("p", class_="subtitulo")
                                        titulo = h2.get_text(strip=True) if h2 else ""
                                        subtitulo = sub.get_text(strip=True).replace("Cod.", "").strip() if sub else ""
                                        
                                        if num in titulo or num in subtitulo:
                                            # Extraer ID real de la URL o del HTML
                                            current_url = driver.current_url
                                            id_match = re.search(r"/oferta/(\d+)", current_url)
                                            real_id = id_match.group(1) if id_match else num
                                            
                                            ids_objetivo.append(real_id)
                                            self._log(f"  ✓ '{num}' encontrado por URL directa: '{titulo}' (ID={real_id})")
                                            encontrado = True
                                            break
                            except Exception as e:
                                self._log(f"    ⚠ Error accediendo a '{num}': {e}")
                        
                        if not encontrado:
                            no_encontrados.append(num)

                    if no_encontrados:
                        self._log(f"  ⚠ No encontrados: {no_encontrados}")

                    if not ids_objetivo:
                        self._log("⚠ Ningún proceso encontrado.")
                        self._log(f"  Códigos actualmente disponibles: {sorted(codigo_map.keys())}")
                        return
                    elif no_encontrados:
                        self._log(f"  → Continuando con los {len(ids_objetivo)} proceso(s) encontrado(s)...")

                # Extraer datos
                self._log(f"\n📋 Extrayendo datos de {len(ids_objetivo)} proceso(s)...")
                todos_procesos = []
                for idx, pid in enumerate(ids_objetivo):
                    self._log(f"\n[{idx+1}/{len(ids_objetivo)}] ID: {pid}")
                    try:
                        datos, items = extraer_datos_oferta(driver, session, pid, self._log)
                        todos_procesos.append((datos, items))
                    except Exception as e:
                        self._log(f"  ⚠ Error: {e}")
                        todos_procesos.append(({
                            "Número de proceso": f"ID {pid}", "Código del proceso": "",
                            "Comprador": "", "Fecha de lanzamiento": "",
                            "Fecha límite de oferta": "", "Inicio de suministros": "",
                            "Fecha fin de suministros": "", "Estado del proceso": "Error",
                            "Moneda de cotización": ""}, []))

                # Guardar Excel
                ruta = os.path.join(CARPETA, "Procesos_Proveedor.xlsx")
                self._log(f"\n💾 Generando Excel...")
                generar_excel(todos_procesos, ruta)
                self._log(f"✅ Excel guardado: {ruta}")

                # Agregar al historial con información detallada
                execution_time = self.elapsed_time if hasattr(self, 'elapsed_time') else 0
                self._add_to_history(ruta, todos_procesos, execution_time, 'completed')

                # Guardar datos para integración CRM y habilitar botón
                self.ultima_descarga_datos = todos_procesos
                self.ultima_descarga_ruta = ruta
                self.btn_crm.config(state="normal")
                self._log("🔗 Botón CRM habilitado - Listo para crear oportunidad")

                # Abrir automáticamente
                os.startfile(ruta)

            finally:
                driver.quit()

        except Exception as e:
            self._log(f"\n❌ Error: {e}")
        finally:
            self.btn_exportar.config(state="normal", text="📥 Exportar a Excel")
            self.progreso.stop()
            self._stop_clock()

    def _iniciar_crm_integration(self):
        """Iniciar el proceso completo de integración con CRM"""
        if not self.crm_username.get().strip() or not self.crm_password.get().strip():
            messagebox.showerror("Credenciales requeridas",
                                 "Ingresa el usuario y contraseña de SIESA CRM antes de continuar.")
            return
        if not self.ultima_descarga_datos or not self.ultima_descarga_ruta:
            self._log("❌ No hay datos de descarga disponibles")
            return
        
        if not os.path.exists(self.ultima_descarga_ruta):
            self._log("❌ Archivo Excel no encontrado")
            return
        
        self.btn_crm.config(state="disabled", text="🔄 Procesando CRM...")
        self.progreso.pack(padx=40, fill="x", pady=(10, 20))  # Mostrar progreso
        self.progreso.start(10)
        self._log("\n🔗 INICIANDO INTEGRACIÓN CON CRM...")
        threading.Thread(target=self._procesar_crm_integration, daemon=True).start()

    def _procesar_crm_integration(self):
        """Proceso completo de integración con CRM en hilo separado"""
        driver_crm = None
        try:
            # 1. Crear driver y login en CRM
            self._log("🔐 Creando driver CRM y haciendo login...")
            driver_crm = crear_driver_crm()
            
            if not login_crm(driver_crm, self.crm_username.get(), self.crm_password.get()):
                self._log("❌ Error en login CRM")
                return
            
            self._log("✅ Login CRM exitoso")
            
            # 2. Crear oportunidad con datos consolidados
            self._log("📋 Creando oportunidad con datos consolidados...")
            oportunidad_url = crear_oportunidad_con_datos(
                driver_crm, 
                self.ultima_descarga_datos, 
                self.ultima_descarga_ruta
            )
            
            if not oportunidad_url:
                self._log("❌ Error creando oportunidad")
                return
            
            self._log("✅ Oportunidad creada exitosamente")
            
            # 3. Subir archivo Excel a la oportunidad
            self._log("📎 Subiendo archivo Excel a la oportunidad...")
            if subir_excel_a_oportunidad(driver_crm, oportunidad_url, self.ultima_descarga_ruta):
                self._log("✅ Archivo Excel subido exitosamente")
                self._log(f"🎉 PROCESO COMPLETADO: Oportunidad creada y Excel adjuntado")
                self._log(f"🔗 URL: {oportunidad_url}")
            else:
                self._log("⚠️ Oportunidad creada pero Error subiendo Excel")
                self._log(f"🔗 URL oportunidad: {oportunidad_url}")
            
            # Mantener ventana abierta por 10 segundos para verificación
            self._log("⏰ Manteniendo ventana CRM abierta por 10 segundos...")
            time.sleep(10)
            
        except Exception as e:
            self._log(f"❌ Error en integración CRM: {e}")
        finally:
            if driver_crm:
                driver_crm.quit()
                self._log("🔒 Driver CRM cerrado")
            
            self.btn_crm.config(state="normal", text="🔗 Crear oportunidad en CRM")
            self.progreso.stop()

    # ── Funciones del Historial ───────────────────────────────────────────────
    def _load_history(self):
        """Cargar el historial de descargas desde la base de datos"""
        # Limpiar historial actual
        for widget in self.history_frame.winfo_children():
            widget.destroy()
        
        # Obtener registros de la base de datos
        try:
            records = get_download_history(limit=8)
            
            if not records:
                tk.Label(self.history_frame, text="No hay descargas anteriores",
                        font=("Segoe UI", 9), bg="white", fg="#999999"
                        ).pack(pady=10)
                return
            
            # Mostrar cada registro
            for i, record in enumerate(records):
                (record_id, filename, filepath, filesize, created_at, 
                 procesos_count, execution_time, status) = record
                
                # Formatear fecha
                date_obj = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
                date_str = date_obj.strftime('%d/%m/%Y %H:%M')
                
                file_info = {
                    'id': record_id,
                    'name': filename,
                    'path': filepath,
                    'size': self._format_size(filesize),
                    'date': date_str,
                    'procesos': procesos_count,
                    'time': execution_time,
                    'status': status
                }
                
                self._add_history_item(file_info, i)
                
        except Exception as e:
            tk.Label(self.history_frame, text=f"Error cargando historial: {str(e)}",
                    font=("Segoe UI", 9), bg="white", fg="#FF6B6B"
                    ).pack(pady=10)
    
    def _add_history_item(self, file_info, index):
        """Agregar un item al historial con información de la base de datos"""
        item_frame = tk.Frame(self.history_frame, bg="white")
        item_frame.pack(fill="x", pady=2)
        
        # Icono de estado
        if file_info['status'] == 'completed':
            icon = "✅"
            icon_color = "#4CAF50"
        elif file_info['status'] == 'error':
            icon = "❌"
            icon_color = "#F44336"
        else:
            icon = "📄"
            icon_color = "#87CEEB"
            
        tk.Label(item_frame, text=icon, font=("Segoe UI", 12),
                bg="white", fg=icon_color
                ).pack(side="left", padx=(5, 8))
        
        # Información del archivo
        info_frame = tk.Frame(item_frame, bg="white")
        info_frame.pack(side="left", fill="x", expand=True)
        
        # Nombre y fecha
        name_text = f"{file_info['name'][:30]}..." if len(file_info['name']) > 30 else file_info['name']
        tk.Label(info_frame, text=name_text,
                font=("Segoe UI", 9, "bold"), bg="white", fg="#4682B4"
                ).pack(anchor="w")
        
        # Información adicional
        details = []
        details.append(f"{file_info['date']}")
        details.append(f"{file_info['size']}")
        if file_info['procesos'] > 0:
            details.append(f"{file_info['procesos']} procesos")
        if file_info['time'] > 0:
            time_str = f"{int(file_info['time']//60)}:{int(file_info['time']%60):02d}"
            details.append(f"⏱️ {time_str}")
        
        tk.Label(info_frame, text=" • ".join(details),
                font=("Segoe UI", 8), bg="white", fg="#999999"
                ).pack(anchor="w")
        
        # Botones
        btn_frame = tk.Frame(item_frame, bg="white")
        btn_frame.pack(side="right", padx=(5, 10))
        
        # Botón abrir
        if os.path.exists(file_info['path']):
            tk.Button(btn_frame, text="Abrir", font=("Segoe UI", 8),
                     command=lambda: self._open_file(file_info['path']),
                     bg="#87CEEB", fg="white", bd=0, padx=6, pady=2
                     ).pack(side="left", padx=(0, 2))
        
        # Botón eliminar (solo si hay ID)
        if 'id' in file_info:
            tk.Button(btn_frame, text="🗑️", font=("Segoe UI", 8),
                     command=lambda: self._delete_history_item(file_info['id']),
                     bg="#FF6B6B", fg="white", bd=0, padx=4, pady=2
                     ).pack(side="left")
    
    def _format_size(self, size_bytes):
        """Formatear tamaño de archivo"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes/1024:.1f} KB"
        else:
            return f"{size_bytes/(1024*1024):.1f} MB"
    
    def _open_file(self, file_path):
        """Abrir un archivo del historial"""
        try:
            if os.path.exists(file_path):
                os.startfile(file_path)
            else:
                self._log(f"❌ Archivo no encontrado: {file_path}")
        except Exception as e:
            self._log(f"❌ Error abriendo archivo: {e}")
    
    def _delete_history_item(self, record_id):
        """Eliminar un item del historial"""
        try:
            delete_download_record(record_id)
            self._load_history()  # Recargar historial
            self._log("🗑️ Registro eliminado del historial")
        except Exception as e:
            self._log(f"❌ Error eliminando registro: {e}")
    
    def _add_to_history(self, file_path, todos_procesos=None, execution_time=0, status='completed'):
        """Agregar un nuevo archivo al historial con información detallada"""
        try:
            # Obtener información del archivo
            filename = os.path.basename(file_path)
            filesize = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            procesos_count = len(todos_procesos) if todos_procesos else 0
            
            # Agregar a la base de datos y obtener ID
            descarga_id = add_download_record(filename, file_path, filesize, procesos_count, execution_time, status)
            
            # Guardar datos detallados de la descarga
            if todos_procesos and status == 'completed':
                save_download_data(descarga_id, todos_procesos)
                self._log(f"💾 Datos guardados en BD: {procesos_count} procesos, {sum(len(items) for _, items in todos_procesos)} ítems")
            
            # Recargar historial
            self._load_history()
            
        except Exception as e:
            self._log(f"❌ Error agregando al historial: {e}")

    # ── Funciones del Reloj ─────────────────────────────────────────────────
    def _start_clock(self):
        """Iniciar el contador de tiempo"""
        self.start_time = time.time()
        self.clock_running = True
        self._update_clock()

    def _stop_clock(self):
        """Detener el contador de tiempo"""
        self.clock_running = False

    def _update_clock(self):
        """Actualizar el display del reloj"""
        if self.clock_running and self.start_time:
            self.elapsed_time = time.time() - self.start_time
            hours = int(self.elapsed_time // 3600)
            minutes = int((self.elapsed_time % 3600) // 60)
            seconds = int(self.elapsed_time % 60)
            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            self.clock_label.config(text=time_str)
            self.after(1000, self._update_clock)  # Actualizar cada segundo


    # ── Función de Ayuda ──────────────────────────────────────────────────────────────
    def abrir_manual(self):
        """Abrir el manual de usuario en Word"""
        try:
            manual_path = os.path.join(CARPETA_INSTRUCTIVO, "Manual_Descarga_Riopaila_Actualizado.docx")
            if os.path.exists(manual_path):
                os.startfile(manual_path)
                self._log("📖 Manual de usuario abierto")
            else:
                messagebox.showwarning("Manual no encontrado", 
                                      f"No se encontró el manual en:\n{manual_path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el manual:\n{e}")
    
    # ── Sistema de Actualización ──────────────────────────────────────────────────────
    def verificar_actualizacion(self):
        """Verificar y aplicar actualizaciones"""
        if not ACTUALIZADOR_DISPONIBLE:
            messagebox.showwarning("Actualización no disponible", 
                                  "El módulo de actualización no está disponible.")
            return
        
        try:
            self._log("🔄 Verificando actualizaciones...")
            actualizar_aplicacion(self)
        except Exception as e:
            self._log(f"❌ Error en actualización: {e}")
            messagebox.showerror("Error", f"Error al verificar actualizaciones:\n{e}")


if __name__ == "__main__":
    app = App()
    app.mainloop()
