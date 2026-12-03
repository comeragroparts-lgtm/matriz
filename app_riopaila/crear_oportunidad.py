from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from datetime import datetime, timedelta
import time

LOGIN_URL = "https://agroparts.siesacrm.com/login/?next=/home/"
CREAR_URL = "https://agroparts.siesacrm.com/opportunities/create/?bc=true"

def crear_driver():
    options = Options()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=options)
    return driver

def login(driver, username, password):
    try:
        print("Login...")
        driver.get(LOGIN_URL)
        time.sleep(3)
        driver.find_element(By.NAME, "username").send_keys(username)
        driver.find_element(By.NAME, "password").send_keys(password)
        driver.find_element(By.XPATH, "//button[contains(text(), 'Iniciar')]").click()
        time.sleep(5)
        return "login" not in driver.current_url.lower()
    except Exception as e:
        print(f"Error login: {e}")
        return False

def seleccionar_cliente(driver):
    """Activa el select de cliente, dispara fun_fk_refreshData y selecciona primera opcion"""
    try:
        print("Campo Cliente Activo Asociado...")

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
        print("  Toggle activado")
        time.sleep(1)

        # 3. Llamar a fun_fk_refreshData directamente en el scope del controller
        print("  Llamando fun_fk_refreshData('riopaila castilla')...")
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
        print("  Llamando fun_fk_refreshData('riopaila castilla')...")
        time.sleep(1)

        # 4. También establecer el search via el isolate scope del ui-select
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
        print("  Scope $select.search establecido")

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
            print(f"  Texto en input: '{texto_input}'")
            
            if "riopaila castilla" not in texto_input.lower():
                print("  Reescribiendo con JavaScript...")
                driver.execute_script("arguments[0].value = 'riopaila castilla';", input_search)
                # Disparar eventos
                driver.execute_script("""
                    var event = new Event('input', { bubbles: true });
                    arguments[0].dispatchEvent(event);
                    var event2 = new Event('change', { bubbles: true });
                    arguments[0].dispatchEvent(event2);
                """, input_search)
            
            print("  send_keys en input de busqueda: OK")
        except Exception as e:
            print(f"  send_keys: {e}")

        # 6. Esperar 6 segundos para la API
        print("  Esperando 6 segundos para la API...")
        time.sleep(6)

        # 7. Tomar screenshot para verificar estado del dropdown
        driver.save_screenshot("debug_cliente_dropdown.png")
        print("  Screenshot guardado: debug_cliente_dropdown.png")

        # 8. Buscar primera opcion - XPath y JS
        print("  Buscando primera opcion...")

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
                    print(f"  XPath: '{primera_opcion.text.strip()[:60]}'")
                    break
            except:
                continue

        # JS fallback - buscar en TODO el documento (el dropdown puede estar fuera del div)
        if not primera_opcion:
            opcion_js = driver.execute_script("""
                var opciones = document.querySelectorAll('a.ui-select-choices-row-inner');
                for (var i = 0; i < opciones.length; i++) {
                    var e = opciones[i];
                    if (e.offsetWidth > 0 && e.offsetHeight > 0) {
                        var txt = e.textContent.trim();
                        if (txt.length > 0) return e;
                    }
                }
                return null;
            """)
            if opcion_js:
                primera_opcion = opcion_js
                print(f"  JS global: '{primera_opcion.text.strip()[:60]}'")

        # 9. Clic en la primera opcion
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
                
                print(f"  Valor guardado en campo: '{valor_guardado}'")
                
                # Si el campo muestra "Digite información", intentar seleccionar nuevamente
                if valor_guardado and "Digite informaci" in valor_guardado:
                    print("  El campo muestra placeholder. Intentando segunda selección...")
                    time.sleep(1)
                    try:
                        # Hacer clic nuevamente en la misma opción
                        ActionChains(driver).move_to_element(primera_opcion).click().perform()
                        time.sleep(2)
                        
                        # Verificar nuevamente
                        for selector in selectores:
                            try:
                                campo_cliente = driver.find_element(By.XPATH, selector)
                                valor_guardado = campo_cliente.text.strip()
                                if valor_guardado and "Digite informaci" not in valor_guardado:
                                    break
                            except:
                                continue
                        
                        print(f"  Valor después de segundo intento: '{valor_guardado}'")
                    except Exception as e:
                        print(f"  Error en segundo intento: {e}")
                
                if valor_guardado and valor_guardado != "" and "Digite informaci" not in valor_guardado:
                    print(f"  *** Cliente seleccionado: '{texto[:60]}' ***")
                    return True
                else:
                    print("  ERROR: El cliente no se guardó en el campo")
                    return False
            except Exception as e:
                print(f"  ERROR verificando campo: {e}")
                return False

        # 10. Debug: mostrar que hay en el DOM del contenedor
        debug = driver.execute_script("""
            var c = document.getElementById('account_FK_field');
            if (!c) return 'no contenedor';
            var ul = c.querySelector('ul.ui-select-choices');
            if (!ul) return 'no ul.ui-select-choices';
            return 'ul display=' + ul.style.display + ' class=' + ul.className + ' items=' + ul.children.length;
        """)
        print(f"  Debug dropdown: {debug}")
        return False

    except Exception as e:
        print(f"  Error seleccionando cliente: {e}")
        return False

def seleccionar_caret(driver, label_texto):
    """Clic en caret de campo ui-select y selecciona la primera opcion valida"""
    try:
        print(f"Campo '{label_texto}'...")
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
                print(f"  *** Seleccionado: '{texto}' ***")
                time.sleep(2)
                driver.execute_script("document.body.click();")
                time.sleep(1)
                return True

        return False
    except Exception as e:
        print(f"  Error en campo '{label_texto}': {e}")
        return False

def llenar_dx_fecha(driver, label_texto, fecha_str):
    """Llenar campo fecha DevExpress buscandolo por su label"""
    try:
        print(f"Campo '{label_texto}'...")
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

        print(f"  *** Fecha establecida: '{fecha_str}' ***")
        return True
    except Exception as e:
        print(f"  Error en campo fecha '{label_texto}': {e}")
        return False

def crear_oportunidad(driver):
    try:
        print("Navegando al formulario de creacion...")
        driver.get(CREAR_URL)
        time.sleep(4)

        # 1. Nombre
        driver.find_element(By.NAME, "name").send_keys("OPORTUNIDAD-RIOPAILA-2024-001")
        print("Nombre: OK")

        # 2. Numero de items
        driver.find_element(By.NAME, "cstm_numero_de_items_de_la_oportunidad").send_keys("20000")
        print("Items: OK")

        # 3. Cliente Activo Asociado - metodo corregido
        if seleccionar_cliente(driver):
            print("Cliente activo: OK")
        else:
            print("Cliente activo: ERROR")

        # 4. Horas: OMITIDO
        print("Horas: OMITIDO")

        # 5. Fecha Y Hora De Correo Recibido
        fecha_ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
        llenar_dx_fecha(driver, "Fecha Y Hora De Correo Recibido", fecha_ahora)

        # 6. Fecha Limite Envio De Oferta
        fecha_limite = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
        llenar_dx_fecha(driver, "Fecha Limite Envio De Oferta", fecha_limite)

        # 7. Origen De La Oportunidad
        seleccionar_caret(driver, "Origen De La Oportunidad")

        # 8. Etapas De la Oportunidad
        seleccionar_caret(driver, "Etapas De la Oportunidad")

        # 9. Captura antes de enviar
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        driver.save_screenshot(f"oportunidad_antes_{timestamp}.png")
        print(f"Captura: oportunidad_antes_{timestamp}.png")

        # 10. Guardar
        print("Enviando formulario...")
        driver.execute_script("document.getElementById('top_bar_button_save_record').click();")
        time.sleep(5)

        # 11. Verificar
        url = driver.current_url
        print(f"URL actual: {url}")

        if "opportunities/detail/" in url:
            driver.save_screenshot(f"oportunidad_creada_{timestamp}.png")
            print(f"Captura: oportunidad_creada_{timestamp}.png")
            print("\n*** OPORTUNIDAD CREADA EXITOSAMENTE ***")
            print(f"URL: {url}")
            return True
        else:
            print("No se creo el registro. Errores:")
            errores = driver.find_elements(By.XPATH, "//div[contains(@class,'error') or contains(@class,'has-error')]//small[contains(text(),'requerido')]")
            for e in errores:
                if e.text.strip():
                    print(f"  - {e.text.strip()}")
            driver.save_screenshot(f"oportunidad_error_{timestamp}.png")
            return False

    except Exception as e:
        print(f"Error creando oportunidad: {e}")
        return False

def main():
    print("CREAR OPORTUNIDAD CRM")
    print("=" * 30)

    driver = crear_driver()
    try:
        if login(driver):
            crear_oportunidad(driver)
        else:
            print("Login fallo")
    except Exception as e:
        print(f"Error general: {e}")
    finally:
        time.sleep(10)
        driver.quit()

if __name__ == "__main__":
    main()
