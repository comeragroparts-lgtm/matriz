"""
Controlador - Lógica de negocio sin credenciales
Versión segura con credenciales inyectadas
"""

import time
import os
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from models import CredencialesCRM, CredencialesRiopaila, OportunidadData, ProcesoRiopaila, ResultadoOperacion


class CRMController:
    """Controlador para operaciones de CRM - SIN CREDENCIALES HARDCODEADAS"""
    
    def __init__(self, credenciales: CredencialesCRM):
        self.credenciales = credenciales
        self.driver = None
        self.wait = None
    
    def crear_driver_crm(self) -> ResultadoOperacion:
        """Crear driver CRM"""
        try:
            options = Options()
            options.add_argument("--start-maximized")
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver, 15)
            
            return ResultadoOperacion(True, "Driver CRM creado exitosamente")
        except Exception as e:
            return ResultadoOperacion(False, "Error creando driver CRM", error=str(e))
    
    def login_crm(self) -> ResultadoOperacion:
        """Login CRM con credenciales inyectadas"""
        try:
            if not self.driver:
                return ResultadoOperacion(False, "Driver no inicializado")
            
            print("CRM: Login...")
            self.driver.get(self.credenciales.login_url)
            time.sleep(3)
            
            self.driver.find_element(By.NAME, "username").send_keys(self.credenciales.username)
            self.driver.find_element(By.NAME, "password").send_keys(self.credenciales.password)
            self.driver.find_element(By.XPATH, "//button[contains(text(), 'Iniciar')]").click()
            time.sleep(5)
            
            # Verificar login exitoso
            if "login" not in self.driver.current_url.lower():
                print("CRM: Login exitoso")
                return ResultadoOperacion(True, "Login CRM exitoso", url=self.driver.current_url)
            else:
                print("CRM: Login fallido")
                return ResultadoOperacion(False, "Login CRM fallido", error="Credenciales incorrectas")
                
        except Exception as e:
            print(f"CRM: Error login: {e}")
            return ResultadoOperacion(False, "Error en login CRM", error=str(e))
    
    def seleccionar_cliente_crm(self) -> ResultadoOperacion:
        """Seleccionar cliente RIOPAILA CASTILLA SA"""
        try:
            print("CRM: Campo Cliente Activo Asociado...")
            
            # 1. Scroll al campo
            self.driver.execute_script("""
                var el = document.getElementById('account_FK_field');
                if (el) el.scrollIntoView({block: 'center'});
            """)
            time.sleep(1)
            
            # 2. Clic en el toggle para abrir el select
            self.driver.execute_script("""
                var c = document.getElementById('account_FK_field');
                if (c) { var t = c.querySelector('span.ui-select-toggle'); if (t) t.click(); }
            """)
            time.sleep(2)
            
            # 3. Disparar la función de refresh data
            self.driver.execute_script("""
                var scope = angular.element(document.getElementById('account_FK_field')).scope();
                if (scope && scope.$select) {
                    scope.$select.search = arguments[0];
                    scope.$select.activate();
                    scope.$select.refreshData();
                    scope.$digest();
                }
            """, "riopaila castilla")
            time.sleep(1)
            
            # 4. Enviar texto en el input de búsqueda
            input_busqueda = self.driver.find_element(By.XPATH, "//input[contains(@ng-model,'$select.search')]")
            input_busqueda.clear()
            input_busqueda.send_keys("riopaila castilla")
            time.sleep(1)
            
            # 5. Esperar y seleccionar primera opción
            time.sleep(6)
            
            opciones = self.driver.find_elements(By.XPATH, "//a[contains(@class,'ui-select-choices-row-inner')]")
            if opciones:
                primera_opcion = opciones[0]
                texto_opcion = primera_opcion.text.strip()
                print(f"CRM: XPath: '{texto_opcion}'")
                
                ActionChains(self.driver).move_to_element(primera_opcion).click().perform()
                time.sleep(2)
                
                # Verificar selección
                campo_cliente = self.driver.find_element(By.XPATH, "//input[@name='account']")
                valor_guardado = campo_cliente.get_attribute("value") or campo_cliente.text
                
                if valor_guardado and "Digite informaci" not in valor_guardado:
                    print(f"CRM: *** Cliente seleccionado: '{texto_opcion}' ***")
                    return ResultadoOperacion(True, f"Cliente seleccionado: {valor_guardado}")
                else:
                    # Intento adicional
                    self.driver.execute_script("arguments[0].click();", primera_opcion)
                    time.sleep(2)
                    valor_final = campo_cliente.get_attribute("value") or campo_cliente.text
                    if valor_final and "Digite informaci" not in valor_final:
                        return ResultadoOperacion(True, f"Cliente seleccionado (2º intento): {valor_final}")
            
            return ResultadoOperacion(False, "No se pudo seleccionar el cliente")
            
        except Exception as e:
            print(f"CRM: Error seleccionando cliente: {e}")
            return ResultadoOperacion(False, "Error seleccionando cliente", error=str(e))
    
    def llenar_dx_fecha(self, label_texto: str, fecha_str: str) -> ResultadoOperacion:
        """Llenar campo fecha DevExpress"""
        try:
            print(f"CRM: Campo '{label_texto}'...")
            
            campo = self.driver.find_element(By.XPATH,
                f"//label[contains(text(),'{label_texto}')]//following::input[contains(@class,'dx-texteditor-input')][1]"
            )
            ActionChains(self.driver).move_to_element(campo).click().perform()
            time.sleep(1)
            
            campo.clear()
            campo.send_keys(fecha_str)
            time.sleep(1)
            
            from selenium.webdriver.common.keys import Keys
            campo.send_keys(Keys.TAB)
            time.sleep(1)
            
            print(f"CRM: *** Fecha establecida: '{fecha_str}' ***")
            return ResultadoOperacion(True, f"Fecha establecida: {fecha_str}")
            
        except Exception as e:
            print(f"CRM: Error en campo fecha '{label_texto}': {e}")
            return ResultadoOperacion(False, f"Error en campo fecha '{label_texto}'", error=str(e))
    
    def seleccionar_caret(self, label_texto: str) -> ResultadoOperacion:
        """Seleccionar opción de dropdown"""
        try:
            print(f"CRM: Campo '{label_texto}'...")
            
            caret = self.driver.find_element(By.XPATH,
                f"//label[contains(text(),'{label_texto}')]//following::i[contains(@class,'caret') and @ng-click][1]"
            )
            ActionChains(self.driver).move_to_element(caret).click().perform()
            time.sleep(2)
            
            opciones = self.wait.until(EC.visibility_of_any_elements_located(
                (By.XPATH, "//a[contains(@class,'ui-select-choices-row-inner')]")
            ))
            
            for opcion in opciones:
                texto = opcion.text.strip()
                if texto and "--" not in texto and "Seleccione" not in texto:
                    ActionChains(self.driver).move_to_element(opcion).click().perform()
                    print(f"CRM: *** Seleccionado: '{texto}' ***")
                    time.sleep(2)
                    self.driver.execute_script("document.body.click();")
                    time.sleep(1)
                    return ResultadoOperacion(True, f"Seleccionado: {texto}")
            
            return ResultadoOperacion(False, "No se encontraron opciones válidas")
            
        except Exception as e:
            print(f"CRM: Error en campo '{label_texto}': {e}")
            return ResultadoOperacion(False, f"Error en campo '{label_texto}'", error=str(e))
    
    def crear_oportunidad_con_datos(self, datos_procesos: list, excel_path: str = "") -> ResultadoOperacion:
        """Crear oportunidad con datos de Riopaila"""
        try:
            if not self.driver:
                return ResultadoOperacion(False, "Driver no inicializado")
            
            print("CRM: Navegando al formulario de creacion...")
            self.driver.get(self.credenciales.crear_url)
            time.sleep(4)
            
            # 1. Nombre
            total_procesos = len(datos_procesos)
            total_items = sum(len(items) for _, items in datos_procesos)
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            nombre = f"PROCESOS RIOPAILA - {fecha_hoy} - {total_procesos} procesos - {total_items} ítems"
            
            self.driver.find_element(By.NAME, "name").send_keys(nombre)
            print(f"CRM: Nombre: OK - '{nombre}'")
            
            # 2. Numero de items
            self.driver.find_element(By.NAME, "cstm_numero_de_items_de_la_oportunidad").send_keys(str(total_items))
            print("CRM: Items: OK")
            
            # 3. Cliente Activo Asociado
            resultado_cliente = self.seleccionar_cliente_crm()
            if not resultado_cliente.exito:
                print("CRM: Error seleccionando cliente")
                return resultado_cliente
            
            # 4. Extraer fecha límite de Riopaila
            fecha_limite_riopaila = self._extraer_fecha_limite(datos_procesos)
            
            # 5. Fecha Y Hora De Correo Recibido
            fecha_ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
            resultado_fecha_correo = self.llenar_dx_fecha("Fecha Y Hora De Correo Recibido", fecha_ahora)
            
            # 6. Fecha Limite Envio De Oferta
            if fecha_limite_riopaila:
                fecha_limite_str = f"{fecha_limite_riopaila} 23:59"
                print(f"CRM: Usando fecha límite de Riopaila: {fecha_limite_str}")
            else:
                fecha_limite = datetime.now() + timedelta(days=30)
                fecha_limite_str = fecha_limite.strftime("%Y-%m-%d %H:%M")
                print("CRM: Usando fecha límite por defecto (+30 días)")
            
            resultado_fecha_limite = self.llenar_dx_fecha("Fecha Limite Envio De Oferta", fecha_limite_str)
            
            # 7. Origen De La Oportunidad
            resultado_origen = self.seleccionar_caret("Origen De La Oportunidad")
            
            # 8. Etapas De la Oportunidad
            resultado_etapa = self.seleccionar_caret("Etapas De la Oportunidad")
            
            # 9. Captura antes de enviar
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            self.driver.save_screenshot(f"oportunidad_antes_{timestamp}.png")
            print(f"CRM: Screenshot guardado: oportunidad_antes_{timestamp}.png")
            
            # 10. Guardar
            print("CRM: Enviando formulario...")
            self.driver.execute_script("document.getElementById('top_bar_button_save_record').click();")
            time.sleep(5)
            
            # 11. Verificar
            url = self.driver.current_url
            print(f"CRM: URL actual después de envío: {url}")
            
            if "opportunities/detail/" in url:
                self.driver.save_screenshot(f"oportunidad_creada_{timestamp}.png")
                print(f"CRM: Screenshot guardado: oportunidad_creada_{timestamp}.png")
                print("CRM: *** OPORTUNIDAD CREADA EXITOSAMENTE ***")
                print(f"CRM: URL: {url}")
                
                oportunidad = OportunidadData(
                    nombre=nombre,
                    items=total_items,
                    fecha_correo=fecha_ahora,
                    fecha_limite=fecha_limite_str,
                    excel_path=excel_path,
                    url_detalle=url
                )
                
                return ResultadoOperacion(True, "Oportunidad creada exitosamente", url=url)
            else:
                print("CRM: No se creo el registro. Errores:")
                errores = self.driver.find_elements(By.XPATH, "//div[contains(@class,'error') or contains(@class,'has-error')]//small[contains(text(),'requerido')]")
                for e in errores:
                    if e.text.strip():
                        print(f"  - {e.text.strip()}")
                self.driver.save_screenshot(f"oportunidad_error_{timestamp}.png")
                return ResultadoOperacion(False, "No se creo el registro", error="Errores de validación")
                
        except Exception as e:
            print(f"CRM: Error creando oportunidad: {e}")
            return ResultadoOperacion(False, "Error creando oportunidad", error=str(e))
    
    def _extraer_fecha_limite(self, procesos_data: list) -> str:
        """Extraer fecha límite de datos de Riopaila"""
        try:
            print(f"CRM: Procesando {len(procesos_data)} procesos para encontrar fecha límite...")
            
            for proceso_id, items in procesos_data:
                print(f"CRM: Proceso {proceso_id} - {len(items)} ítems")
                
                if isinstance(proceso_id, dict):
                    for key, value in proceso_id.items():
                        if key == "Fecha límite de oferta" or "fecha límite de oferta" in key.lower():
                            if value and isinstance(value, str):
                                print(f"CRM:  Encontrado '{key}': '{value}'")
                                try:
                                    fecha_str = value.strip()
                                    if " " in fecha_str:
                                        fecha_str = fecha_str.split(" ")[0]
                                    
                                    if "-" in fecha_str and len(fecha_str.split("-")) == 3:
                                        partes = fecha_str.split("-")
                                        if len(partes[0]) == 2 and len(partes[1]) == 2 and len(partes[2]) == 4:
                                            dia, mes, año = partes[0], partes[1], partes[2]
                                            fecha_limite_riopaila = f"{año}-{mes}-{dia}"
                                            print(f"CRM: Fecha límite encontrada: {fecha_limite_riopaila}")
                                            return fecha_limite_riopaila
                                except Exception as e:
                                    print(f"CRM: Error parseando fecha '{value}': {e}")
                                    continue
            
            return ""
        except Exception as e:
            print(f"CRM: Error extrayendo fecha límite: {e}")
            return ""
    
    def subir_excel_a_oportunidad(self, oportunidad_url: str, excel_path: str) -> ResultadoOperacion:
        """Subir Excel a oportunidad"""
        try:
            if not self.driver or not os.path.exists(excel_path):
                return ResultadoOperacion(False, "Driver o archivo no disponible")
            
            print("CRM: Navegando a oportunidad...")
            self.driver.get(oportunidad_url)
            time.sleep(3)
            
            print("CRM: Esperando a que cargue la página completamente...")
            time.sleep(5)
            
            # Buscar botón de adjuntos
            print("CRM: Buscando botón de adjuntos...")
            
            adjuntos_selectors = [
                "//button[contains(@id, 'attachment')]",
                "//button[contains(@id, 'adjuntos')]",
                "//button[contains(@id, 'attach')]",
                "//button[contains(@id, 'file')]",
                "//button[contains(@id, 'new_icon_opportunities_attachments')]",
                "//button[contains(@class, 'attachment')]",
                "//button[contains(@class, 'adjuntos')]",
                "//button[contains(@class, 'attach')]",
                "//button[contains(@class, 'file')]",
                "//a[contains(@id, 'attachment')]",
                "//a[contains(@id, 'adjuntos')]",
                "//a[contains(@id, 'attach')]",
                "//a[contains(@id, 'file')]",
                "//a[contains(@class, 'attachment')]",
                "//a[contains(@class, 'adjuntos')]",
                "//a[contains(@class, 'attach')]",
                "//a[contains(@class, 'file')]",
                "//button[contains(text(), 'Adjuntar')]",
                "//button[contains(text(), 'Adjuntos')]",
                "//button[contains(text(), 'Archivo')]",
                "//a[contains(text(), 'Adjuntar')]",
                "//a[contains(text(), 'Adjuntos')]",
                "//a[contains(text(), 'Archivo')]",
                "//input[contains(@type, 'file')]",
                "//input[contains(@name, 'file')]",
                "//input[contains(@name, 'attachment')]",
                "//input[contains(@name, 'adjuntos')]",
                "//input[contains(@id, 'file')]",
                "//input[contains(@id, 'attachment')]",
                "//input[contains(@id, 'adjuntos')]"
            ]
            
            boton_adjuntos = None
            for selector in adjuntos_selectors:
                try:
                    elementos = self.driver.find_elements(By.XPATH, selector)
                    if elementos:
                        for elem in elementos:
                            if elem.is_displayed() and elem.is_enabled():
                                boton_adjuntos = elem
                                print(f"CRM: Botón encontrado con selector: {selector}")
                                break
                        if boton_adjuntos:
                            break
                except:
                    continue
            
            if boton_adjuntos:
                # Hacer scroll al botón
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_adjuntos)
                time.sleep(1)
                
                # Hacer clic
                ActionChains(self.driver).move_to_element(boton_adjuntos).click().perform()
                time.sleep(2)
                
                # Buscar input de archivo
                input_file = None
                for _ in range(3):
                    try:
                        input_file = self.driver.find_element(By.XPATH, "//input[@type='file']")
                        if input_file:
                            break
                    except:
                        time.sleep(1)
                
                if input_file:
                    input_file.send_keys(excel_path)
                    time.sleep(2)
                    
                    # Buscar botón de subir/confirmar
                    subir_selectors = [
                        "//button[contains(text(), 'Subir')]",
                        "//button[contains(text(), 'Upload')]",
                        "//button[contains(text(), 'Guardar')]",
                        "//button[contains(text(), 'Save')]",
                        "//button[contains(text(), 'Confirmar')]",
                        "//button[contains(text(), 'OK')]",
                        "//button[contains(@type, 'submit')]",
                        "//input[contains(@type, 'submit')]"
                    ]
                    
                    for selector in subir_selectors:
                        try:
                            botones = self.driver.find_elements(By.XPATH, selector)
                            for btn in botones:
                                if btn.is_displayed() and btn.is_enabled():
                                    btn.click()
                                    time.sleep(2)
                                    break
                        except:
                            continue
                    
                    print("CRM: Archivo Excel subido exitosamente")
                    return ResultadoOperacion(True, "Excel subido exitosamente")
                else:
                    print("CRM: No se encontró input de archivo")
            else:
                print("CRM: No se encontró ningún botón de adjuntos")
            
            return ResultadoOperacion(False, "No se pudo subir el archivo")
            
        except Exception as e:
            print(f"CRM: Error subiendo Excel: {e}")
            return ResultadoOperacion(False, "Error subiendo Excel", error=str(e))
    
    def cerrar(self):
        """Cerrar driver"""
        if self.driver:
            try:
                self.driver.quit()
                print("CRM: Driver cerrado")
            except:
                pass


class RiopailaController:
    """Controlador para operaciones de Riopaila - SIN CREDENCIALES HARDCODEADAS"""
    
    def __init__(self, credenciales: CredencialesRiopaila):
        self.credenciales = credenciales
        self.driver = None
        self.session = None
    
    def login_riopaila(self) -> ResultadoOperacion:
        """Login en Riopaila con credenciales inyectadas"""
        try:
            import requests
            
            print("Riopaila: Login requests...")
            session = requests.Session()
            
            login_data = {
                'username': self.credenciales.username,
                'password': self.credenciales.password
            }
            
            response = session.post(self.credenciales.login_url, data=login_data)
            
            if response.status_code == 200 and "login" not in response.url:
                self.session = session
                print("Riopaila: Login exitoso")
                return ResultadoOperacion(True, "Login Riopaila exitoso")
            else:
                print("Riopaila: Login fallido")
                return ResultadoOperacion(False, "Login Riopaila fallido", error="Credenciales incorrectas")
                
        except Exception as e:
            print(f"Riopaila: Error login: {e}")
            return ResultadoOperacion(False, "Error en login Riopaila", error=str(e))
    
    def crear_driver_riopaila(self) -> ResultadoOperacion:
        """Crear driver headless para Riopaila"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            
            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
            
            self.driver = webdriver.Chrome(options=options)
            
            return ResultadoOperacion(True, "Driver Riopaila creado exitosamente")
        except Exception as e:
            return ResultadoOperacion(False, "Error creando driver Riopaila", error=str(e))
    
    def transferir_cookies(self) -> ResultadoOperacion:
        """Transferir cookies de requests a Selenium"""
        try:
            if not self.session or not self.driver:
                return ResultadoOperacion(False, "Session o driver no inicializado")
            
            for c in self.session.cookies:
                self.driver.add_cookie({
                    'name': c.name,
                    'value': c.value,
                    'domain': 'rioaliados.avanti-lean.com'
                })
            
            print("Riopaila: Cookies transferidas exitosamente")
            return ResultadoOperacion(True, "Cookies transferidas exitosamente")
        except Exception as e:
            return ResultadoOperacion(False, "Error transfiriendo cookies", error=str(e))
    
    def cerrar(self):
        """Cerrar driver y session"""
        if self.driver:
            try:
                self.driver.quit()
                print("Riopaila: Driver cerrado")
            except:
                pass
        
        if self.session:
            try:
                self.session.close()
                print("Riopaila: Session cerrada")
            except:
                pass
