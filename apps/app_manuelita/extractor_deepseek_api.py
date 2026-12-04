import pandas as pd
import os
import time
import re
import json
import requests
from datetime import datetime
from selenium import webdriver

# Importar sistema de historial de descargas
try:
    from historial_descargas import registrar_descarga_extractor
    HISTORIAL_DISPONIBLE = True
except ImportError:
    HISTORIAL_DISPONIBLE = False
    def registrar_descarga_extractor(*args, **kwargs):
        pass  # Función vacía si no está disponible
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import ElementClickInterceptedException, ElementNotInteractableException, StaleElementReferenceException, TimeoutException

class ExtractorDeepSeekAPI:
    def __init__(self, api_key="sk-aa26f1ca2500418fa6d912af98528eaa"):
        self.driver = None
        self.excel_path = None
        self.datos_excel = None
        self.procesos_a_procesar = []
        self.resultados_finales = []
        self.api_key = api_key
        self.deepseek_url = "https://api.deepseek.com/v1/chat/completions"
        
    def consultar_deepseek(self, prompt, html_content=None):
        """Consultar la API de DeepSeek para analizar navegación"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Construir el mensaje
            messages = [
                {
                    "role": "system",
                    "content": "Eres un experto en web scraping y análisis de HTML. Tu tarea es analizar la estructura de páginas web y extraer información específica. Responde solo con JSON válido."
                }
            ]
            
            if html_content:
                messages.append({
                    "role": "user",
                    "content": f"{prompt}\n\nHTML de la página:\n{html_content[:4000]}..."  # Limitar HTML
                })
            else:
                messages.append({
                    "role": "user",
                    "content": prompt
                })
            
            data = {
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.1,
                "max_tokens": 2000,
                "response_format": {"type": "json_object"}
            }
            
            print(f"Consultando DeepSeek API...")
            response = requests.post(self.deepseek_url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                return json.loads(content)
            else:
                print(f"Error en API DeepSeek: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Error consultando DeepSeek: {str(e)}")
            return None
    
    def analizar_estructura_pagina(self, url, descripcion):
        """Analizar la estructura HTML de una página usando DeepSeek"""
        try:
            print(f"Analizando estructura de {descripcion}...")
            
            # Navegar a la URL
            self.driver.get(url)
            time.sleep(3)
            
            # Obtener HTML
            html_content = self.driver.page_source
            
            # Prompt para DeepSeek
            prompt = f"""
            Analiza esta página HTML de un portal de proveedores. Encuentra:
            1. Selectores CSS o XPATH para encontrar botones "Gestionar"
            2. Selectores para encontrar la tabla de detalles de procesos
            3. Selectores para extraer: Código, Cantidad, Unidad de Medida, Descripción
            4. Cualquier información sobre filtros o paginación
            
            Responde en formato JSON con esta estructura:
            {{
                "botones_gestionar": ["selector1", "selector2"],
                "tabla_detalles": "selector_tabla",
                "campos_datos": {{
                    "codigo": "selector_codigo",
                    "cantidad": "selector_cantidad",
                    "und_medida": "selector_unidad",
                    "descripcion": "selector_descripcion"
                }},
                "filtros": ["selector_filtro"],
                "observaciones": "texto"
            }}
            """
            
            resultado = self.consultar_deepseek(prompt, html_content)
            
            if resultado:
                print(f"[OK] Análisis completado para {descripcion}")
                print(f"Botones encontrados: {resultado.get('botones_gestionar', [])}")
                print(f"Tabla detalles: {resultado.get('tabla_detalles', 'No encontrada')}")
                return resultado
            else:
                print(f"[ERROR] No se pudo analizar {descripcion}")
                return None
                
        except Exception as e:
            print(f"Error analizando página: {str(e)}")
            return None
    
    def _es_numero_valido(self, texto):
        """Validar si un texto representa una cantidad válida (no un código)"""
        import re
        if not texto:
            return False
        texto_limpio = texto.strip()
        texto_numerico = re.sub(r'[.,\s]', '', texto_limpio)
        if texto_numerico.isdigit():
            num = int(texto_numerico)
            # Validar rango realista para cantidades (1-10000)
            # Excluir códigos de producto que suelen ser más largos
            if 1 <= num <= 10000:
                # Si el número tiene más de 4 dígitos, verificar que no sea un código
                if num > 9999:
                    return False
                # Si está en un contexto de código, rechazar
                contexto = texto.lower()
                if any(palabra in contexto for palabra in ['código', 'codigo', 'id', 'ref', 'sku']):
                    return False
                return True
        return False

    def _extraer_numero(self, texto):
        """Extraer el primer número válido de un texto (evitando códigos de producto)"""
        import re
        if not texto:
            return ''
        
        # Caso especial: si el texto es solo un número largo, es probablemente un código
        texto_limpio = texto.strip()
        if re.match(r'^\d{5,}$', texto_limpio):
            return ''
        
        # Buscar decimales primero
        decimales = re.findall(r'\b\d{1,3}(?:[.,]\d{1,3})\b', texto)
        for num_str in decimales:
            # Limpiar y validar
            num_limpio = num_str.replace(',', '.')
            try:
                num = float(num_limpio)
                if 0.1 <= num <= 10000:
                    return num_str
            except:
                continue
        
        # Buscar números enteros pequeños
        enteros = re.findall(r'\b\d{1,4}\b', texto)
        for num_str in enteros:
            num_limpio = num_str.replace(',', '').replace('.', '')
            if num_limpio.isdigit():
                num = int(num_limpio)
                if 1 <= num <= 10000:
                    # Validar contexto
                    contexto = texto.lower()
                    indice = contexto.find(num_str)
                    if indice >= 0:
                        # Verificar contexto alrededor del número
                        inicio = max(0, indice - 5)
                        fin = min(len(contexto), indice + len(num_str) + 5)
                        contexto_cercano = contexto[inicio:fin]
                        
                        # Si está cerca de palabras clave de código, rechazar
                        if any(palabra in contexto_cercano for palabra in ['código', 'codigo', 'id', 'ref', 'sku']):
                            continue
                        
                        # Si es parte de un número más largo, rechazar
                        if indice > 0 and contexto[indice-1].isdigit():
                            continue
                        if indice + len(num_str) < len(contexto) and contexto[indice + len(num_str)].isdigit():
                            continue
                    
                    return num_str
        
        return ''

    def extraer_datos_gridauxarticulos(self):
        """Extrae codigo, can, und y desc larga directamente de Gridauxarticulos usando los selectores identificados"""
        datos = {
            'cantidad': '',
            'und_medida': '',
            'codigo': '',
            'descripcion_larga': ''
        }
        try:
            # Esperar a que la tabla cargue
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//table[contains(@id, 'GridauxarticulosContainerTbl') or contains(@id, 'Gridauxarticulos')]"))
                )
            except:
                pass

            # Buscar tabla principal de artículos
            tablas = self.driver.find_elements(By.XPATH, "//table[contains(@id, 'GridauxarticulosContainerTbl') or contains(@id, 'Gridauxarticulos')]")
            if not tablas:
                return datos
            
            tabla = tablas[0]
            
            # Índices de columnas confirmados en Gridauxarticulos de Manuelita:
            # Celda 3: Código, Celda 6: Cantidad, Celda 7: Unidad (ej: 'CU'), Celda 9: Más Info (Desc Larga)
            col_indices = {
                'codigo': 3,
                'can': 6,
                'und': 7,
                'desc_larga': 9
            }
            
            # Intentar detectar columnas dinámicamente si los encabezados tienen setSort o texto
            encabezados = tabla.find_elements(By.XPATH, ".//tr[1]//th | .//tr[1]//td")
            for idx, enc in enumerate(encabezados):
                html = (enc.get_attribute('innerHTML') or '').upper()
                texto = enc.text.strip().upper()
                if 'SETSORT(3)' in html or 'CÓDIGO' in texto or 'CODIGO' in texto:
                    col_indices['codigo'] = idx
                elif 'SETSORT(9)' in html or 'MÁS INFO' in texto or 'MAS INFO' in texto:
                    col_indices['desc_larga'] = idx
                elif 'UNIDAD' in texto or 'U.M.' in texto:
                    col_indices['und'] = idx
                elif 'CANTIDAD' in texto or 'CANT.' in texto:
                    col_indices['can'] = idx
            
            # Si tanto can como und quedaron con el mismo índice 6, separar a 6 y 7
            if col_indices['can'] == col_indices['und']:
                col_indices['und'] = col_indices['can'] + 1
            
            print(f"[DEBUG] Gridauxarticulos columnas identificadas: {col_indices}")
            
            # Analizar filas de datos (omitiendo encabezado)
            filas = tabla.find_elements(By.TAG_NAME, "tr")
            for fila_idx, fila in enumerate(filas[1:]):
                celdas = fila.find_elements(By.TAG_NAME, "td")
                if len(celdas) < 4:
                    continue
                
                # Debug de todas las celdas encontradas
                for c_idx, c in enumerate(celdas):
                    print(f"[DEBUG] Fila {fila_idx} Celda {c_idx}: '{c.text.strip()}'")
                
                # Código (columna 3 / setSort 3)
                if not datos['codigo'] and col_indices['codigo'] < len(celdas):
                    celda = celdas[col_indices['codigo']]
                    texto_cod = celda.text.strip()
                    if not texto_cod:
                        sub = celda.find_elements(By.XPATH, ".//input | .//span")
                        if sub:
                            texto_cod = (sub[0].get_attribute('value') or sub[0].text or '').strip()
                    if texto_cod:
                        datos['codigo'] = texto_cod
                        print(f"[DEBUG] Código extraído de Grid: {datos['codigo']}")
                
                # Cantidad (columna 6)
                if not datos['cantidad'] and col_indices['can'] < len(celdas):
                    celda = celdas[col_indices['can']]
                    texto_can = celda.text.strip()
                    if not texto_can:
                        sub = celda.find_elements(By.XPATH, ".//input | .//span")
                        if sub:
                            texto_can = (sub[0].get_attribute('value') or sub[0].text or '').strip()
                    num = self._extraer_numero(texto_can)
                    if num:
                        datos['cantidad'] = num
                        print(f"[DEBUG] Cantidad extraída de Grid: {datos['cantidad']}")
                
                # Unidad (columna 7) - verificar que NO sea numérico
                if not datos['und_medida'] and col_indices['und'] < len(celdas):
                    celda = celdas[col_indices['und']]
                    texto_und = celda.text.strip()
                    if not texto_und:
                        sub = celda.find_elements(By.XPATH, ".//input | .//span")
                        if sub:
                            texto_und = (sub[0].get_attribute('value') or sub[0].text or '').strip()
                    if texto_und and not texto_und.replace('.', '').isdigit() and len(texto_und) <= 15:
                        datos['und_medida'] = texto_und
                        print(f"[DEBUG] Unidad extraída de Grid: {datos['und_medida']}")
                
                # Si celda 7 no fue asignada pero existe y es texto alfabético corto:
                if not datos['und_medida'] and len(celdas) > 7:
                    t7 = celdas[7].text.strip()
                    if t7 and not t7.replace('.', '').isdigit() and len(t7) <= 10:
                        datos['und_medida'] = t7
                        print(f"[DEBUG] Unidad extraída de Celda 7: {datos['und_medida']}")
                
                # Descripción Larga / Más Info (setSort 9)
                if not datos['descripcion_larga'] and col_indices['desc_larga'] < len(celdas):
                    celda = celdas[col_indices['desc_larga']]
                    texto_desc = celda.text.strip()
                    title_attr = celda.get_attribute('title') or ''
                    
                    # Si el texto es 'Más Info.' o similar, buscar en atributo title o hijos
                    if not texto_desc or 'MÁS INFO' in texto_desc.upper() or 'MAS INFO' in texto_desc.upper():
                        if title_attr and 'MÁS INFO' not in title_attr.upper():
                            texto_desc = title_attr.strip()
                        else:
                            sub_elems = celda.find_elements(By.XPATH, ".//*")
                            for se in sub_elems:
                                t = se.get_attribute('title') or se.text or ''
                                if len(t.strip()) > 5 and 'MÁS INFO' not in t.upper():
                                    texto_desc = t.strip()
                                    break
                    
                    if texto_desc and 'MÁS INFO' not in texto_desc.upper() and 'MAS INFO' not in texto_desc.upper():
                        datos['descripcion_larga'] = texto_desc
                        print(f"[DEBUG] Desc Larga extraída de Grid: {datos['descripcion_larga'][:60]}")
                
                if datos['codigo'] and datos['cantidad'] and datos['und_medida'] and datos['descripcion_larga']:
                    break
                    
        except Exception as e:
            print(f"[DEBUG] Error en extraer_datos_gridauxarticulos: {str(e)}")
            
        return datos

    def extraer_datos_local(self):
        """Extraer datos directamente del HTML usando Selenium como respaldo"""
        try:
            print(f"[DEBUG] Intentando extracción local...")
            
            datos = {
                'cantidad': '',
                'und_medida': 'UN',
                'codigo': '',
                'descripcion_corta': '',
                'descripcion_larga': '',
                'fecha_entrega': '',
                'lugar_entrega': '',
                'observaciones': '',
                'confianza': 'media'
            }

            # PRIMERO: Extraer directamente de la tabla Gridauxarticulos identificada
            datos_grid = self.extraer_datos_gridauxarticulos()
            if datos_grid.get('codigo'):
                datos['codigo'] = datos_grid['codigo']
            if datos_grid.get('cantidad'):
                datos['cantidad'] = datos_grid['cantidad']
            if datos_grid.get('und_medida'):
                datos['und_medida'] = datos_grid['und_medida']
            if datos_grid.get('descripcion_larga'):
                datos['descripcion_larga'] = datos_grid['descripcion_larga']
            
            # Buscar cantidad en la página - solo aceptar números válidos
            try:
                cantidad_elem = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Cantidad') or contains(text(), 'Cant.')]/following-sibling::*[1]")
                if cantidad_elem:
                    texto_cantidad = cantidad_elem.text.strip()
                    if self._es_numero_valido(texto_cantidad):
                        datos['cantidad'] = texto_cantidad
                        print(f"[DEBUG] Cantidad encontrada localmente: {datos['cantidad']}")
            except:
                pass
            
            # BÚSQUEDA ESPECÍFICA: Buscar en la tabla de artículos con IDs conocidos
            try:
                print(f"[DEBUG] Buscando en tabla específica de artículos...")
                
                # Estrategia 1: Buscar por IDs específicos de la tabla de artículos
                ids_cantidad = [
                    "W0353W0210vGAUXPROCESOARTICULOCANTIDADSOLICITADA_0001",
                    "vGAUXPROCESOARTICULOCANTIDADSOLICITADA_0001",
                    "GAUXPROCESOARTICULOCANTIDADSOLICITADA_0001"
                ]
                
                for id_cantidad in ids_cantidad:
                    try:
                        elem = self.driver.find_element(By.ID, id_cantidad)
                        if elem:
                            texto = elem.text.strip()
                            numero = self._extraer_numero(texto)
                            if numero:
                                datos['cantidad'] = numero
                                print(f"[DEBUG] Cantidad encontrada (ID específico): {datos['cantidad']}")
                                break
                    except:
                        continue
                
                # Estrategia 2: Buscar en la tabla Gridauxarticulos (MÉTODO MEJORADO)
                if not datos['cantidad']:
                    try:
                        tabla_articulos = self.driver.find_element(By.ID, "W0353W0210GridauxarticulosContainerTbl")
                        filas = tabla_articulos.find_elements(By.TAG_NAME, "tr")
                        
                        print(f"[DEBUG] Tabla encontrada con {len(filas)} filas")
                        
                        for fila_idx, fila in enumerate(filas):
                            celdas = fila.find_elements(By.TAG_NAME, "td")
                            
                            if len(celdas) >= 10:  # Validar que tenga la estructura correcta
                                print(f"[DEBUG] Analizando fila {fila_idx} con {len(celdas)} celdas")
                                
                                # Extraer cantidad de la celda 2 (confirmado por diagnóstico)
                                try:
                                    celda_cantidad = celdas[2].text.strip()
                                    numero = self._extraer_numero(celda_cantidad)
                                    if numero and self._es_numero_valido(numero):
                                        datos['cantidad'] = numero
                                        print(f"[DEBUG] Cantidad encontrada (celda 2): {datos['cantidad']}")
                                        break
                                except Exception as e:
                                    print(f"[DEBUG] Error en celda cantidad: {str(e)[:30]}")
                                    continue
                        
                        # Si no se encontró cantidad válida, no asignar nada
                        if not datos['cantidad']:
                            print(f"[WARNING] No se encontró cantidad válida en la tabla")
                    
                    except Exception as e:
                        print(f"[DEBUG] Error buscando tabla de artículos: {str(e)[:50]}")
                        pass
                
                # Estrategia 3: Buscar por spans que contengan "CANTIDADSOLICITADA"
                if not datos['cantidad']:
                    try:
                        spans = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'CANTIDADSOLICITADA')]")
                        for span in spans:
                            texto = span.text.strip()
                            numero = self._extraer_numero(texto)
                            if numero and self._es_numero_valido(numero):
                                datos['cantidad'] = numero
                                print(f"[DEBUG] Cantidad encontrada (span CANTIDADSOLICITADA): {datos['cantidad']}")
                                break
                    except:
                        pass
                
                # Estrategia 4: Buscar en tablas con diseño diferente (para procesos como 7767, 7765)
                if not datos['cantidad']:
                    try:
                        # Buscar todas las tablas que puedan contener información de productos
                        tablas_alternativas = []
                        
                        # IDs alternativos posibles para tablas
                        ids_tablas_alternativas = [
                            "GridauxarticulosContainerTbl",
                            "W0199GridauxarticulosContainerTbl",
                            "W0353GridauxarticulosContainerTbl",
                            "vGridauxarticulosContainerTbl",
                            "GridArticulos",
                            "tblArticulos",
                            "tableArticulos"
                        ]
                        
                        for id_tabla in ids_tablas_alternativas:
                            try:
                                tabla = self.driver.find_element(By.ID, id_tabla)
                                tablas_alternativas.append(tabla)
                                print(f"[DEBUG] Tabla alternativa encontrada: {id_tabla}")
                            except:
                                continue
                        
                        # Si no se encontraron por ID, buscar por atributos comunes
                        if not tablas_alternativas:
                            try:
                                # Buscar tablas con clases o atributos típicos
                                tablas_xpath = self.driver.find_elements(By.XPATH, "//table[contains(@class, 'articulo') or contains(@class, 'Articulo') or contains(@id, 'Articulo') or contains(@class, 'grid')]")
                                tablas_alternativas.extend(tablas_xpath)
                                print(f"[DEBUG] Tablas alternativas por XPath: {len(tablas_xpath)}")
                            except:
                                pass
                        
                        # Analizar cada tabla alternativa
                        for tabla_idx, tabla in enumerate(tablas_alternativas):
                            try:
                                filas = tabla.find_elements(By.TAG_NAME, "tr")
                                print(f"[DEBUG] Analizando tabla alternativa {tabla_idx} con {len(filas)} filas")
                                
                                for fila_idx, fila in enumerate(filas):
                                    celdas = fila.find_elements(By.TAG_NAME, "td")
                                    
                                    # Buscar en diferentes posiciones de celdas (diseños variables)
                                    if len(celdas) >= 3:  # Mínimo 3 celdas para considerar
                                        print(f"[DEBUG] Tabla {tabla_idx} - Fila {fila_idx}: {len(celdas)} celdas")
                                        
                                        # Intentar extraer cantidad de diferentes posiciones
                                        posiciones_cantidad = [1, 2, 3, 0]  # Diferentes posiciones posibles
                                        
                                        for pos in posiciones_cantidad:
                                            if pos < len(celdas):
                                                try:
                                                    texto_celda = celdas[pos].text.strip()
                                                    numero = self._extraer_numero(texto_celda)
                                                    if numero and self._es_numero_valido(numero):
                                                        datos['cantidad'] = numero
                                                        print(f"[DEBUG] Cantidad encontrada (tabla {tabla_idx}, fila {fila_idx}, celda {pos}): {datos['cantidad']}")
                                                        
                                                        # Extraer código de la misma fila si está disponible
                                                        if not datos['codigo']:
                                                            for pos_codigo in range(len(celdas)):
                                                                texto_codigo = celdas[pos_codigo].text.strip()
                                                                if texto_codigo.isdigit() and len(texto_codigo) >= 6:
                                                                    datos['codigo'] = texto_codigo
                                                                    print(f"[DEBUG] Código encontrado (celda {pos_codigo}): {datos['codigo']}")
                                                                    break
                                                        
                                                        break
                                                except:
                                                    continue
                                        
                                        if datos['cantidad']:
                                            break
                                
                                if datos['cantidad']:
                                    break
                                    
                            except Exception as e:
                                print(f"[DEBUG] Error analizando tabla alternativa {tabla_idx}: {str(e)[:30]}")
                                continue
                                
                    except Exception as e:
                        print(f"[DEBUG] Error en búsqueda de tablas alternativas: {str(e)[:30]}")
                        pass
                            
            except Exception as e:
                print(f"[DEBUG] Error en búsqueda específica: {str(e)[:50]}")
                pass
            
            # Buscar unidad de medida específica de la tabla
            try:
                ids_unidad = [
                    "W0353W0210vGAUXPROCESOARTICULOUNIDADMEDIDA_0001",
                    "vGAUXPROCESOARTICULOUNIDADMEDIDA_0001",
                    "GAUXPROCESOARTICULOUNIDADMEDIDA_0001"
                ]
                
                for id_unidad in ids_unidad:
                    try:
                        elem = self.driver.find_element(By.ID, id_unidad)
                        if elem:
                            texto = elem.text.strip()
                            if texto and len(texto) <= 10:
                                datos['und_medida'] = texto
                                print(f"[DEBUG] Unidad encontrada (ID específico): {datos['und_medida']}")
                                break
                    except:
                        continue
            except:
                pass
            
            # Si no encontró unidad, buscar por método general
            if not datos['und_medida'] or datos['und_medida'] == 'UN':
                try:
                    um_elem = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Unidad') or contains(text(), 'U.M.')]/following-sibling::*[1]")
                    if um_elem:
                        um_texto = um_elem.text.strip()
                        unidades_validas = ['UN', 'CU', 'KG', 'MT', 'LT', 'GR', 'ML', 'MM', 'CM', 'M', 'PZ', 'PZAS']
                        if um_texto.upper() in unidades_validas or len(um_texto) <= 5:
                            datos['und_medida'] = um_texto
                except:
                    pass
            
            # Buscar código de producto específico de la tabla
            try:
                print(f"[DEBUG] Buscando código de producto...")
                
                # Estrategia 1: Buscar en tabla de artículos específica
                try:
                    tabla_articulos = self.driver.find_element(By.ID, "W0353W0210GridauxarticulosContainerTbl")
                    filas = tabla_articulos.find_elements(By.TAG_NAME, "tr")
                    
                    for fila in filas:
                        celdas = fila.find_elements(By.TAG_NAME, "td")
                        
                        # Buscar en celda 3 (posición del código según diagnóstico)
                        if len(celdas) >= 4:
                            for i, celda in enumerate(celdas):
                                texto = celda.text.strip()
                                # Validar que sea un código (número de 5-10 dígitos)
                                if texto.isdigit() and 5 <= len(texto) <= 10:
                                    # No tomar si es cantidad (generalmente menor o igual a 10000)
                                    num_int = int(texto)
                                    if num_int > 1000:  # Códigos suelen ser más grandes que cantidades
                                        datos['codigo'] = texto
                                        print(f"[DEBUG] Código encontrado (tabla artículos): {datos['codigo']}")
                                        break
                        if datos['codigo']:
                            break
                except:
                    pass
                
                # Estrategia 2: Buscar spans con CODIGOEXT
                if not datos['codigo']:
                    try:
                        spans_codigo = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'CODIGOEXT')]")
                        for span in spans_codigo:
                            texto = span.text.strip()
                            if texto.isdigit() and 5 <= len(texto) <= 10:
                                datos['codigo'] = texto
                                print(f"[DEBUG] Código encontrado (span CODIGOEXT): {datos['codigo']}")
                                break
                    except:
                        pass
                
                # Estrategia 3: Buscar en spans con CODIGO (excluyendo moneda)
                if not datos['codigo']:
                    try:
                        spans_codigo = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'CODIGO')]")
                        for span in spans_codigo:
                            texto = span.text.strip()
                            span_id = span.get_attribute('id')
                            # Evitar el span de moneda
                            if 'MONEDA' not in span_id.upper() and texto.isdigit() and 5 <= len(texto) <= 10:
                                datos['codigo'] = texto
                                print(f"[DEBUG] Código encontrado (span CODIGO): {datos['codigo']}")
                                break
                    except:
                        pass
                
                # Estrategia 4: Buscar texto "CÓDIGO" y obtener siguiente elemento
                if not datos['codigo']:
                    try:
                        elementos_codigo = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'CÓDIGO') or contains(text(), 'CODIGO')]")
                        for elem in elementos_codigo:
                            try:
                                siguiente = elem.find_element(By.XPATH, "./following-sibling::*[1]")
                                texto = siguiente.text.strip()
                                if texto.isdigit() and 5 <= len(texto) <= 10:
                                    datos['codigo'] = texto
                                    print(f"[DEBUG] Código encontrado (siguiente a 'CÓDIGO'): {datos['codigo']}")
                                    break
                            except:
                                continue
                    except:
                        pass
                
                # Estrategia 5: Buscar en la misma fila de "CÓDIGO"
                if not datos['codigo']:
                    try:
                        elementos_codigo = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'CÓDIGO') or contains(text(), 'CODIGO')]")
                        for elem in elementos_codigo:
                            try:
                                fila = elem.find_element(By.XPATH, "./ancestor::tr")
                                celdas = fila.find_elements(By.TAG_NAME, "td")
                                for celda in celdas:
                                    texto = celda.text.strip()
                                    if texto.isdigit() and 5 <= len(texto) <= 10:
                                        datos['codigo'] = texto
                                        print(f"[DEBUG] Código encontrado (fila de 'CÓDIGO'): {datos['codigo']}")
                                        break
                                if datos['codigo']:
                                    break
                            except:
                                continue
                    except:
                        pass
                
                # Estrategia 6: Buscar patrones de códigos alfanuméricos
                if not datos['codigo']:
                    try:
                        # Patrones como: ABC12345, 12345-ABC, etc.
                        import re
                        page_text = self.driver.page_source
                        patrones = re.findall(r'\b[A-Z]{2,4}\d{4,}\b|\b\d{4,}[A-Z]{2,4}\b', page_text)
                        if patrones:
                            datos['codigo'] = patrones[0]
                            print(f"[DEBUG] Código encontrado (patrón alfanumérico): {datos['codigo']}")
                    except:
                        pass
                        
            except Exception as e:
                print(f"[DEBUG] Error en búsqueda de código: {str(e)[:50]}")
                pass
            
            # Buscar fecha de entrega
            try:
                print(f"[DEBUG] Buscando fecha de entrega...")
                
                # Estrategia 1: Buscar en tabla de artículos (varios IDs posibles)
                ids_tabla = [
                    "W0353W0210GridauxarticulosContainerTbl",
                    "GridauxarticulosContainerTbl",
                    "W0199GridauxarticulosContainerTbl"
                ]
                
                fecha_encontrada = ""
                for id_tabla in ids_tabla:
                    try:
                        tabla_articulos = self.driver.find_element(By.ID, id_tabla)
                        filas = tabla_articulos.find_elements(By.TAG_NAME, "tr")
                        
                        for fila in filas:
                            celdas = fila.find_elements(By.TAG_NAME, "td")
                            for celda in celdas:
                                texto = celda.text.strip()
                                
                                # Buscar patrones de fecha específicos
                                import re
                                
                                # Formato YYYYMMDD (como 20260510)
                                if re.search(r'\b20\d{6}\b', texto):  # 20XXXXXX
                                    fecha_match = re.search(r'\b(20\d{6})\b', texto)
                                    if fecha_match:
                                        fecha_yyyymmdd = fecha_match.group(1)
                                        # Convertir a formato DD/MM/YYYY
                                        año = fecha_yyyymmdd[:4]
                                        mes = fecha_yyyymmdd[4:6]
                                        dia = fecha_yyyymmdd[6:8]
                                        fecha_formateada = f"{dia}/{mes}/{año}"
                                        fecha_encontrada = fecha_formateada
                                        print(f"[DEBUG] Fecha encontrada (YYYYMMDD): {fecha_encontrada}")
                                        break
                                
                                # Formato DD/MM/YYYY
                                elif re.search(r'\b\d{2}/\d{2}/\d{4}\b', texto):
                                    fecha_match = re.search(r'\b(\d{2}/\d{2}/\d{4})\b', texto)
                                    if fecha_match:
                                        fecha_encontrada = fecha_match.group(1)
                                        print(f"[DEBUG] Fecha encontrada (DD/MM/YYYY): {fecha_encontrada}")
                                        break
                                
                                # Formato YYYY-MM-DD
                                elif re.search(r'\b\d{4}-\d{2}-\d{2}\b', texto):
                                    fecha_match = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', texto)
                                    if fecha_match:
                                        fecha_iso = fecha_match.group(1)
                                        # Convertir a DD/MM/YYYY
                                        año, mes, dia = fecha_iso.split('-')
                                        fecha_formateada = f"{dia}/{mes}/{año}"
                                        fecha_encontrada = fecha_formateada
                                        print(f"[DEBUG] Fecha encontrada (ISO): {fecha_encontrada}")
                                        break
                                
                                # Buscar palabras clave y extraer fecha cercana
                                elif any(palabra in texto.upper() for palabra in ['ENTREGA', 'FECHA', 'SOLICITUD']):
                                    # Buscar números de 8 dígitos que podrían ser fechas
                                    numeros = re.findall(r'\b\d{8}\b', texto)
                                    for num in numeros:
                                        if num.startswith('20'):  # Años 2000+
                                            año = num[:4]
                                            mes = num[4:6]
                                            dia = num[6:8]
                                            if 1 <= int(mes) <= 12 and 1 <= int(dia) <= 31:
                                                fecha_formateada = f"{dia}/{mes}/{año}"
                                                fecha_encontrada = fecha_formateada
                                                print(f"[DEBUG] Fecha encontrada (palabra clave): {fecha_encontrada}")
                                                break
                            
                            if fecha_encontrada:
                                break
                        if fecha_encontrada:
                            break
                    except:
                        continue
                    if fecha_encontrada:
                        break
                
                # Estrategia 2: Buscar spans con ENTREGA o DIRECCIONENTREGA
                if not fecha_encontrada:
                    try:
                        spans_entrega = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'ENTREGA') or contains(@id, 'DIRECCIONENTREGA')]")
                        for span in spans_entrega:
                            texto = span.text.strip()
                            
                            # Extraer fecha del texto
                            import re
                            if re.search(r'\b20\d{6}\b', texto):
                                fecha_match = re.search(r'\b(20\d{6})\b', texto)
                                if fecha_match:
                                    fecha_yyyymmdd = fecha_match.group(1)
                                    año = fecha_yyyymmdd[:4]
                                    mes = fecha_yyyymmdd[4:6]
                                    dia = fecha_yyyymmdd[6:8]
                                    fecha_formateada = f"{dia}/{mes}/{año}"
                                    fecha_encontrada = fecha_formateada
                                    print(f"[DEBUG] Fecha encontrada (span ENTREGA): {fecha_encontrada}")
                                    break
                    except:
                        pass
                
                # Estrategia 3: Buscar en toda la página patrones de fecha válidos
                if not fecha_encontrada:
                    try:
                        page_text = self.driver.page_source
                        import re
                        
                        # Buscar todos los YYYYMMDD que sean fechas válidas
                        fechas = re.findall(r'\b20\d{6}\b', page_text)
                        for fecha_str in fechas:
                            año = int(fecha_str[:4])
                            mes = int(fecha_str[4:6])
                            dia = int(fecha_str[6:8])
                            
                            # Validar que sea una fecha realista
                            if 2020 <= año <= 2030 and 1 <= mes <= 12 and 1 <= dia <= 31:
                                fecha_formateada = f"{dia:02d}/{mes:02d}/{año}"
                                fecha_encontrada = fecha_formateada
                                print(f"[DEBUG] Fecha encontrada (página completa): {fecha_encontrada}")
                                break
                    except:
                        pass
                
                if fecha_encontrada:
                    datos['fecha_entrega'] = fecha_encontrada
                else:
                    datos['fecha_entrega'] = ''
                    
            except Exception as e:
                print(f"[DEBUG] Error en búsqueda de fecha: {str(e)[:50]}")
                datos['fecha_entrega'] = ''
            
            # Buscar lugar de entrega
            try:
                # Buscar en spans con DIRECCIONENTREGA
                spans_lugar = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'DIRECCIONENTREGA')]")
                for span in spans_lugar:
                    texto = span.text.strip()
                    if texto and len(texto) > 10:
                        # Extraer solo el lugar (no la fecha)
                        import re
                        # Buscar texto después de la fecha
                        texto_sin_fecha = re.sub(r'\b20\d{6}\b', '', texto).strip()
                        texto_sin_fecha = re.sub(r'Fecha de entrega solicitud:', '', texto_sin_fecha).strip()
                        if texto_sin_fecha:
                            datos['lugar_entrega'] = texto_sin_fecha
                            print(f"[DEBUG] Lugar encontrado: {datos['lugar_entrega']}")
                            break
            except:
                pass
            
            # Buscar descripción del producto
            try:
                print(f"[DEBUG] Buscando descripción del producto...")
                
                descripcion_encontrada = ""
                
                # Estrategia 1: Buscar en la misma tabla donde están cantidades y códigos
                ids_tabla = [
                    "W0353W0210GridauxarticulosContainerTbl",
                    "GridauxarticulosContainerTbl",
                    "W0199GridauxarticulosContainerTbl"
                ]
                
                for id_tabla in ids_tabla:
                    try:
                        tabla_articulos = self.driver.find_element(By.ID, id_tabla)
                        filas = tabla_articulos.find_elements(By.TAG_NAME, "tr")
                        
                        print(f"[DEBUG] Buscando descripciones en tabla {id_tabla} con {len(filas)} filas")
                        
                        for fila_idx, fila in enumerate(filas):
                            celdas = fila.find_elements(By.TAG_NAME, "td")
                            
                            if len(celdas) >= 10:  # Tabla con 10 columnas (confirmado por diagnóstico)
                                print(f"[DEBUG] Fila {fila_idx}: {len(celdas)} celdas")
                                
                                # Extraer descripción de celdas específicas según diagnóstico
                                try:
                                    # Celda 5: Descripción corta
                                    desc_corta_celda = celdas[5].text.strip()
                                    if desc_corta_celda and len(desc_corta_celda) > 10:
                                        # Limpiar descripción corta
                                        desc_corta_limpia = re.sub(r'\s+\d{8,}$', '', desc_corta_celda)
                                        desc_corta_limpia = re.sub(r'\s+', ' ', desc_corta_limpia).strip()
                                        
                                        if len(desc_corta_limpia) > 10:
                                            datos['descripcion_corta'] = desc_corta_limpia
                                            print(f"[DEBUG] Descripción corta encontrada (celda 5): {desc_corta_limpia[:50]}...")
                                    
                                    # Celda 9: Descripción larga
                                    desc_larga_celda = celdas[9].text.strip()
                                    if desc_larga_celda and len(desc_larga_celda) > 15:
                                        # Limpiar descripción larga
                                        desc_larga_limpia = re.sub(r'\s+', ' ', desc_larga_celda).strip()
                                        desc_larga_limpia = re.sub(r'\s*-\s*MANUELITA.*$', '', desc_larga_limpia)
                                        desc_larga_limpia = re.sub(r'\s*-\s*ACEITES.*$', '', desc_larga_limpia)
                                        
                                        if len(desc_larga_limpia) > 10:
                                            datos['descripcion_larga'] = desc_larga_limpia
                                            print(f"[DEBUG] Descripción larga encontrada (celda 9): {desc_larga_limpia[:50]}...")
                                    
                                    # Si tenemos ambas descripciones, marcar como encontrada
                                    if datos.get('descripcion_corta') or datos.get('descripcion_larga'):
                                        descripcion_encontrada = datos.get('descripcion_larga', datos.get('descripcion_corta', ''))
                                        print(f"[DEBUG] Descripciones extraídas exitosamente de la tabla")
                                        break
                                        
                                except Exception as e:
                                    print(f"[DEBUG] Error extrayendo descripciones de celdas específicas: {str(e)[:50]}")
                                    continue
                                
                                if descripcion_encontrada:
                                    break
                        if descripcion_encontrada:
                            break
                    except Exception as e:
                        print(f"[DEBUG] Error buscando en tabla {id_tabla}: {str(e)[:50]}")
                        continue
                    if descripcion_encontrada:
                        break
                
                # Estrategia 2: Buscar en toda la página patrones de descripción
                if not descripcion_encontrada:
                    try:
                        page_text = self.driver.page_source
                        
                        # Buscar textos que contengan palabras clave de productos
                        import re
                        texto_completo = page_text
                        
                        # Extraer textos entre etiquetas que puedan ser descripciones
                        textos_extraidos = re.findall(r'>([^<]{20,200})<', texto_completo)
                        
                        for texto in textos_extraidos:
                            texto = texto.strip()
                            
                            # Filtrar textos que parezcan descripciones de productos
                            if (len(texto) > 15 and 
                                not texto.startswith('Estimado Proveedor') and
                                not texto.startswith('RFQ') and
                                not 'javascript' in texto.lower() and
                                not 'function' in texto.lower() and
                                not texto.isdigit() and
                                any(palabra in texto.upper() for palabra in ['ARBOL', 'MANGUERA', 'ACOPLE', 'KIT', 'MOTOR', 'BOMBA', 'VALVULA', 'TUBO', 'CONEXION', 'SELLO', 'BUJE', 'RODAMIENTO', 'FILTRO'])):
                                
                                # Limpiar la descripción
                                texto_limpio = re.sub(r'\s+', ' ', texto)
                                texto_limpio = texto_limpio.strip()
                                
                                # Eliminar sufijos no deseados
                                texto_limpio = re.sub(r'\s*-\s*MANUELITA.*$', '', texto_limpio)
                                texto_limpio = re.sub(r'\s*-\s*ACEITES.*$', '', texto_limpio)
                                
                                if len(texto_limpio) > 15 and len(texto_limpio) < 200:
                                    descripcion_encontrada = texto_limpio
                                    print(f"[DEBUG] Descripción encontrada (página): {descripcion_encontrada[:50]}...")
                                    break
                    except:
                        pass
                
                # Estrategia 3: Buscar en títulos de proceso
                if not descripcion_encontrada:
                    try:
                        # Buscar en títulos que contengan información del producto
                        titulos = self.driver.find_elements(By.XPATH, "//title | //h1 | //h2 | //h3")
                        for titulo in titulos:
                            texto = titulo.text.strip()
                            if 'RFQ' in texto and 'Solicitud' in texto:
                                # Extraer la parte después de "RFQ Solicitud de Cotización - "
                                if ' - ' in texto:
                                    partes = texto.split(' - ')
                                    if len(partes) >= 2:
                                        posible_desc = partes[1].strip()
                                        # Limpiar el nombre de la empresa
                                        posible_desc = re.sub(r'\s*-\s*[A-Z\s\.]+$', '', posible_desc)
                                        if len(posible_desc) > 10:
                                            descripcion_encontrada = posible_desc
                                            print(f"[DEBUG] Descripción encontrada (título): {descripcion_encontrada[:50]}...")
                                            break
                    except:
                        pass
                
                # Estrategia 4: Buscar spans con descripción específica
                if not descripcion_encontrada:
                    try:
                        spans_desc = self.driver.find_elements(By.XPATH, "//span[contains(@id, 'DESCRIPCION') or contains(@id, 'PRODUCTO')]")
                        for span in spans_desc:
                            texto = span.text.strip()
                            if len(texto) > 10 and not texto.startswith('Estimado'):
                                descripcion_encontrada = texto
                                print(f"[DEBUG] Descripción encontrada (span): {descripcion_encontrada[:50]}...")
                                break
                    except:
                        pass
                
                if descripcion_encontrada:
                    datos['descripcion_larga'] = descripcion_encontrada
                    # Descripción corta: primeras palabras o hasta el primer número
                    palabras = descripcion_encontrada.split()
                    desc_corta = ""
                    for palabra in palabras:
                        if palabra.isdigit():
                            break
                        desc_corta += palabra + " "
                        if len(desc_corta) > 80:
                            break
                    
                    if desc_corta.strip():
                        datos['descripcion_corta'] = desc_corta.strip()
                    else:
                        datos['descripcion_corta'] = descripcion_encontrada[:80]
                else:
                    # Si no se encuentra descripción específica, dejar vacío en lugar del genérico
                    datos['descripcion_larga'] = ''
                    datos['descripcion_corta'] = ''
                    
            except Exception as e:
                print(f"[DEBUG] Error en búsqueda de descripción: {str(e)[:50]}")
                datos['descripcion_larga'] = ''
                datos['descripcion_corta'] = ''
            
            # Si no se encontró cantidad, NO buscar números genéricos (evita falsos positivos como el 99 del proceso)
            if not datos['cantidad']:
                print(f"[WARNING] No se encontró cantidad válida, evitando asignación de placeholder")
                # No asignar nada para evitar cantidades incorrectas
            
            if datos['cantidad'] or datos['codigo'] or datos['descripcion_larga']:
                print(f"[OK] Extracción local exitosa")
                return datos
            else:
                print(f"[DEBUG] Extracción local no encontró datos")
                return None
                
        except Exception as e:
            print(f"[DEBUG] Error en extracción local: {str(e)}")
            return None
    
    def tomar_captura_tabla(self, proceso_id):
        """Toma captura de pantalla de la tabla del proceso y de la pantalla completa"""
        try:
            carpeta_capturas = os.path.join("c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION", "capturas_procesos")
            os.makedirs(carpeta_capturas, exist_ok=True)
            
            time.sleep(1.5)
            
            # Buscar tabla principal de artículos para captura recortada
            tablas = self.driver.find_elements(By.XPATH, "//table[contains(@id, 'GridauxarticulosContainerTbl') or contains(@id, 'Gridauxarticulos')]")
            if tablas:
                tabla = tablas[0]
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tabla)
                time.sleep(1)
                
                ruta_tabla = os.path.join(carpeta_capturas, f"tabla_proceso_{proceso_id}.png")
                tabla.screenshot(ruta_tabla)
                print(f"[CAPTURA] [OK] Tabla guardada: {ruta_tabla}")
            
            # Captura de pantalla completa
            ruta_pantalla = os.path.join(carpeta_capturas, f"pantalla_proceso_{proceso_id}.png")
            self.driver.save_screenshot(ruta_pantalla)
            print(f"[CAPTURA] [OK] Pantalla completa guardada: {ruta_pantalla}")
            return True
        except Exception as e:
            print(f"[WARNING] No se pudo tomar captura para proceso {proceso_id}: {e}")
            return False

    def extraer_cantidad_correcta(self, proceso_id, html_detalle=None):
        """Usar DeepSeek para extraer datos, con respaldo local"""
        try:
            if not html_detalle:
                # Si no tenemos HTML, navegar al detalle
                if not self.navegar_a_detalle(proceso_id):
                    return None
                html_detalle = self.driver.page_source
            
            # Tomar capturas de la tabla y pantalla para evidencia
            self.tomar_captura_tabla(proceso_id)
            
            # PRIMERO: Intentar extracción local
            print(f"[INFO] Intentando extracción local primero...")
            datos_local = self.extraer_datos_local()
            
            if datos_local and datos_local.get('cantidad'):
                print(f"[OK] Datos extraídos localmente exitosamente")
                return datos_local
            
            # SEGUNDO: Intentar con DeepSeek si la extracción local falló o está incompleta
            print(f"[INFO] Extracción local incompleta, intentando con DeepSeek API...")
            
            prompt = f"""
            Analiza este HTML de una página de detalle de proceso/proveedor.
            Busca ESPECÍFICAMENTE la información del producto o servicio.
            
            INSTRUCCIONES DETALLADAS:
            1. Busca tablas con información de productos/items
            2. Busca etiquetas como "Cantidad:", "Cantidad", "Cant:", "Cantidad Requerida"
            3. Busca números pequeños (1-1000) que representen cantidades
            4. La unidad de medida suele estar cerca: UN, CU, KG, MT, LT, etc.
            5. Busca también el código del producto y descripción
            
            FORMATO JSON REQUERIDO:
            {{
                "cantidad_encontrada": "número de cantidad",
                "unidad_medida": "UN/CU/KG/etc",
                "codigo_producto": "código",
                "descripcion_corta": "descripción",
                "descripcion_larga": "descripción completa",
                "confianza": "alta/media/baja",
                "razonamiento": "explicación"
            }}
            
            IMPORTANTE: Si no encuentras cantidad, indica "No encontrada"
            """
            
            resultado = self.consultar_deepseek(prompt, html_detalle)
            
            if resultado:
                cantidad = resultado.get('cantidad_encontrada', '')
                unidad = resultado.get('unidad_medida', '')
                codigo = resultado.get('codigo_producto', resultado.get('codigo', ''))
                desc_corta = resultado.get('descripcion_corta', '')
                desc_larga = resultado.get('descripcion_larga', resultado.get('descripcion', ''))
                confianza = resultado.get('confianza', 'baja')
                
                print(f"DeepSeek encontró:")
                print(f"  - Cantidad: {cantidad} {unidad}")
                print(f"  - Código: {codigo}")
                print(f"  - Confianza: {confianza}")
                
                # Validar que la cantidad no sea el número de proceso
                if cantidad and str(cantidad) == str(proceso_id):
                    print(f"[ERROR] DeepSeek devolvió número de proceso como cantidad")
                    cantidad = ''
                
                # Si DeepSeek no encontró cantidad pero local sí, usar local
                if (not cantidad or cantidad == 'No encontrada') and datos_local:
                    print(f"[INFO] Usando datos de extracción local como respaldo")
                    return datos_local
                
                # Si DeepSeek encontró datos, usarlos
                if cantidad and cantidad != 'No encontrada':
                    return {
                        'cantidad': cantidad,
                        'und_medida': unidad if unidad else 'UN',
                        'codigo': codigo,
                        'descripcion_corta': desc_corta,
                        'descripcion_larga': desc_larga,
                        'fecha_entrega': resultado.get('fecha_entrega', ''),
                        'lugar_entrega': resultado.get('lugar_entrega', ''),
                        'observaciones': resultado.get('observaciones', ''),
                        'confianza': confianza
                    }
            
            # Si todo falló pero tenemos datos locales, usarlos
            if datos_local:
                print(f"[INFO] Usando respaldo local")
                return datos_local
            
            return None
            
        except Exception as e:
            print(f"[ERROR] Error extrayendo datos: {str(e)}")
            # Intentar respaldo local en caso de error
            try:
                return self.extraer_datos_local()
            except:
                return None
    
    def buscar_proceso_en_tabla(self, proceso_id):
        """Buscar un proceso específico usando el campo de búsqueda"""
        try:
            proceso_id_str = str(proceso_id).strip()
            print(f"[DEBUG] Buscando proceso {proceso_id_str} usando filtro...")
            
            # Intentar usar el campo de búsqueda vFILTRO2
            try:
                # Buscar el campo de filtro
                filtro = self.driver.find_element(By.ID, "vFILTRO2")
                if filtro:
                    # Limpiar y escribir el número de proceso
                    filtro.clear()
                    time.sleep(0.5)
                    filtro.send_keys(proceso_id_str)
                    time.sleep(0.5)
                    
                    # Disparar evento de búsqueda
                    self.driver.execute_script("document.getElementById('vFILTRO2').dispatchEvent(new Event('input', { bubbles: true }));")
                    time.sleep(0.5)
                    self.driver.execute_script("document.getElementById('vFILTRO2').dispatchEvent(new Event('change', { bubbles: true }));")
                    time.sleep(0.5)
                    
                    # Simular Enter
                    filtro.send_keys(u'\ue007')  # Código de Enter
                    time.sleep(3)
                    
                    print(f"[DEBUG] Búsqueda ejecutada para proceso {proceso_id_str}")
                    return True
                    
            except Exception as e:
                print(f"[DEBUG] Error usando filtro: {str(e)}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Buscando proceso: {str(e)}")
            return False
    
    def navegar_a_detalle(self, proceso_id):
        """Navegar a la página de detalle de un proceso específico"""
        try:
            print(f"Navegando a detalle del proceso {proceso_id}...")
            
            # Volver a la lista de procesos
            self.driver.get("https://proveedoresmanuelita.egixia.app/negotiation.wwparticipacionenprocesos.aspx")
            time.sleep(3)
            
            proceso_id_str = str(proceso_id).strip()
            print(f"[DEBUG] Buscando proceso {proceso_id_str}...")
            
            # PRIMERO: Intentar buscar usando el filtro
            if self.buscar_proceso_en_tabla(proceso_id):
                print(f"[DEBUG] Filtro aplicado, esperando resultados...")
            
            # SEGUNDO: Buscar el número de proceso en la tabla actual
            try:
                xpath_proceso = f"//*[contains(text(), '{proceso_id_str}')]"
                elementos = self.driver.find_elements(By.XPATH, xpath_proceso)
                print(f"[DEBUG] Elementos con texto '{proceso_id_str}': {len(elementos)}")
                
                # VALIDACIÓN: Si no se encuentra el proceso, no intentar navegar
                if not elementos:
                    print(f"[ERROR] Proceso {proceso_id_str} no encontrado en el portal - omitiendo")
                    return False
                
                if elementos:
                    # Buscar la fila (tr) que contiene el proceso
                    fila_proceso = None
                    for elem in elementos:
                        try:
                            parent = elem
                            for _ in range(5):
                                parent = parent.find_element(By.XPATH, "..")
                                tag = parent.tag_name.lower()
                                if tag == 'tr':
                                    fila_proceso = parent
                                    print(f"[DEBUG] Fila del proceso encontrada")
                                    break
                                if tag == 'table':
                                    break
                            if fila_proceso:
                                break
                        except:
                            continue
                    
                    if fila_proceso:
                        # Buscar el botón Gestionar dentro de la fila
                        botones = fila_proceso.find_elements(By.XPATH, ".//input[@value='Gestionar']")
                        print(f"[DEBUG] Botones Gestionar en la fila: {len(botones)}")
                        
                        if not botones:
                            # Buscar en toda la página
                            botones = self.driver.find_elements(By.XPATH, "//input[@value='Gestionar']")
                            print(f"[DEBUG] Botones en toda la página: {len(botones)}")
                        
                        # Intentar con cada botón
                        for i, boton in enumerate(botones[:3]):  # Máximo 3 intentos
                            try:
                                if boton.is_displayed() and boton.is_enabled():
                                    # Hacer scroll al botón
                                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
                                    time.sleep(1)
                                    
                                    # Intentar click
                                    try:
                                        boton.click()
                                    except:
                                        self.driver.execute_script("arguments[0].click();", boton)
                                    
                                    time.sleep(3)
                                    
                                    # Verificar navegación
                                    if 'participacionenprocesos' not in self.driver.current_url.lower():
                                        print(f"[OK] Navegación exitosa al detalle")
                                        return True
                                    
                            except Exception as e:
                                print(f"[DEBUG] Error con botón {i+1}: {str(e)}")
                                continue
                
                # Si no se encontró en la fila, buscar cualquier botón Gestionar disponible
                print(f"[DEBUG] Buscando botones disponibles en la página...")
                
                # Esperar un momento para que la página cargue completamente
                time.sleep(2)
                
                # Hacer scroll a la tabla para ver los botones
                try:
                    tablas = self.driver.find_elements(By.TAG_NAME, "table")
                    if tablas:
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tablas[0])
                        time.sleep(1)
                except:
                    pass
                
                # Buscar botones Gestionar con múltiples estrategias
                botones = self.driver.find_elements(By.XPATH, "//input[@value='Gestionar']")
                
                if not botones:
                    # Intentar con otras variantes
                    botones = self.driver.find_elements(By.XPATH, "//input[contains(@value, 'Gestionar')]")
                
                if not botones:
                    # Intentar buscar por clase
                    botones = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'Btn') and contains(@value, 'Gestionar')]")
                
                print(f"[DEBUG] Total botones Gestionar encontrados: {len(botones)}")
                
                # Si encontramos el proceso pero no hay botones, hacer clic directo en el enlace del proceso
                if not botones and elementos:
                    print(f"[DEBUG] Intentando navegación alternativa por el proceso...")
                    try:
                        # Buscar un enlace <a> dentro del elemento del proceso
                        for elem in elementos:
                            try:
                                # Subir hasta encontrar un elemento cliqueable o la fila
                                parent = elem
                                for _ in range(3):
                                    # Intentar hacer clic en el elemento mismo
                                    try:
                                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", parent)
                                        time.sleep(1)
                                        parent.click()
                                        time.sleep(3)
                                        if 'participacionenprocesos' not in self.driver.current_url.lower():
                                            print(f"[OK] Navegación exitosa por clic en proceso!")
                                            return True
                                    except:
                                        pass
                                    # Subir al padre
                                    parent = parent.find_element(By.XPATH, "..")
                            except:
                                continue
                    except Exception as e:
                        print(f"[DEBUG] Navegación alternativa falló: {str(e)[:50]}")
                
                if botones:
                    # Intentar con cada botón
                    for i, boton in enumerate(botones[:5]):
                        try:
                            boton_id = boton.get_attribute('id')
                            print(f"[DEBUG] Intentando con botón {i+1}: ID={boton_id}")
                            
                            # Scroll al botón (incluso si no es visible)
                            try:
                                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
                                time.sleep(1)
                            except:
                                pass
                            
                            # Intentar múltiples métodos de click
                            click_exitoso = False
                            
                            # 1. Click JavaScript (funciona incluso si no es visible)
                            try:
                                self.driver.execute_script("arguments[0].click();", boton)
                                print(f"[DEBUG] JS click exitoso")
                                click_exitoso = True
                            except Exception as e2:
                                print(f"[DEBUG] JS click falló: {str(e2)[:50]}")
                            
                            # 2. Click normal con ActionChains
                            if not click_exitoso:
                                try:
                                    ActionChains(self.driver).move_to_element(boton).pause(0.5).click().perform()
                                    print(f"[DEBUG] ActionChains click exitoso")
                                    click_exitoso = True
                                except Exception as e1:
                                    print(f"[DEBUG] ActionChains falló: {str(e1)[:50]}")
                            
                            # 3. Click directo
                            if not click_exitoso:
                                try:
                                    boton.click()
                                    print(f"[DEBUG] Click directo exitoso")
                                    click_exitoso = True
                                except Exception as e3:
                                    print(f"[DEBUG] Click directo falló: {str(e3)[:50]}")
                            
                            if click_exitoso:
                                time.sleep(4)
                                
                                # Verificar navegación
                                current_url = self.driver.current_url.lower()
                                print(f"[DEBUG] URL después del click: {current_url}")
                                
                                if 'participacionenprocesos' not in current_url:
                                    print(f"[OK] Navegación exitosa!")
                                    return True
                                else:
                                    print(f"[DEBUG] Aún en página de procesos, intentando siguiente botón...")
                                
                        except Exception as e:
                            print(f"[DEBUG] Error con botón {i+1}: {str(e)[:80]}")
                            continue
                
                print(f"[ERROR] No se pudo navegar al detalle del proceso {proceso_id}")
                return False
                
            except Exception as e:
                print(f"[ERROR] Buscando proceso: {str(e)}")
                return False
                
        except Exception as e:
            print(f"Error navegando a detalle: {str(e)}")
            return False
    
    def descargar_excel_portal(self):
        """Descargar el Excel actualizado del portal"""
        try:
            print("[DESCARGANDO] Buscando opción de descarga en el portal...")
            
            # Navegar a la página de procesos
            self.driver.get("https://proveedoresmanuelita.egixia.app/negotiation.wwparticipacionenprocesos.aspx")
            time.sleep(3)
            
            # Buscar botones de exportación/descarga
            botones_descarga = []
            
            # Estrategia 1: Buscar botones con texto "Exportar", "Descargar", "Excel"
            textos_busqueda = ["Exportar", "Descargar", "Excel", "Export", "Download"]
            for texto in textos_busqueda:
                try:
                    botones = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{texto}')]")
                    for btn in botones:
                        if btn.tag_name.lower() in ['button', 'input', 'a'] or btn.get_attribute('onclick'):
                            botones_descarga.append(btn)
                except:
                    continue
            
            # Estrategia 2: Buscar por IDs típicos
            ids_exportar = ["EXPORTAR", "BTNEXPORTAR", "EXPORT", "BTN_EXCEL", "DESCARGAR"]
            for id_btn in ids_exportar:
                try:
                    btn = self.driver.find_element(By.ID, id_btn)
                    botones_descarga.append(btn)
                except:
                    continue
            
            # Estrategia 3: Buscar enlaces que terminen en .xlsx
            try:
                enlaces_excel = self.driver.find_elements(By.XPATH, "//a[contains(@href, '.xlsx') or contains(@href, 'excel') or contains(@href, 'export')]")
                botones_descarga.extend(enlaces_excel)
            except:
                pass
            
            print(f"[DEBUG] Botones de descarga encontrados: {len(botones_descarga)}")
            
            # Intentar hacer clic en cada botón encontrado
            for i, boton in enumerate(botones_descarga[:5]):  # Máximo 5 intentos
                try:
                    boton_texto = boton.text.strip() or boton.get_attribute('value') or boton.get_attribute('id') or 'Sin texto'
                    print(f"[DEBUG] Intentando botón {i+1}: '{boton_texto}'")
                    
                    # Scroll al botón
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
                    time.sleep(1)
                    
                    # Hacer clic
                    try:
                        boton.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", boton)
                    
                    print(f"[OK] Click realizado en botón de descarga")
                    time.sleep(5)  # Esperar a que se descargue
                    
                    # Verificar si se descargó un archivo
                    descargas_path = os.path.expanduser("~/Downloads")
                    if os.path.exists(descargas_path):
                        archivos = [f for f in os.listdir(descargas_path) if f.endswith('.xlsx')]
                        if archivos:
                            # Obtener el archivo más reciente
                            archivos.sort(key=lambda x: os.path.getmtime(os.path.join(descargas_path, x)), reverse=True)
                            archivo_reciente = archivos[0]
                            
                            # Mover a nuestra carpeta
                            origen = os.path.join(descargas_path, archivo_reciente)
                            destino = os.path.join("c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION\\descargas", f"ExportOfertasProveedor-{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
                            
                            os.makedirs(os.path.dirname(destino), exist_ok=True)
                            os.rename(origen, destino)
                            
                            print(f"[OK] Excel descargado: {destino}")
                            
                            # Registrar en historial de descargas
                            try:
                                nombre_archivo = os.path.basename(destino)
                                registrar_descarga_extractor(
                                    nombre_archivo=nombre_archivo,
                                    ruta_completa=destino,
                                    estado="exitoso",
                                    detalles="Descarga automática del portal"
                                )
                                print(f"[OK] Descarga registrada en historial")
                            except Exception as e:
                                print(f"[WARNING] No se pudo registrar en historial: {e}")
                            
                            return destino
                    
                except Exception as e:
                    print(f"[DEBUG] Error con botón {i+1}: {str(e)[:50]}")
                    continue
            
            # Si no se pudo descargar, usar archivo local como respaldo
            print("[WARNING] No se pudo descargar Excel del portal, usando archivo local...")
            return "c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION\\descargas\\ExportOfertasProveedor-239.xlsx"
            
        except Exception as e:
            print(f"[ERROR] Descargando Excel: {str(e)}")
            return "c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION\\descargas\\ExportOfertasProveedor-239.xlsx"

    def configurar_driver(self):
        """Configurar Chrome WebDriver"""
        try:
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
            
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # ← MODO SILENCIOSO
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("[OK] Driver configurado exitosamente")
            return True
            
        except Exception as e:
            print(f"[ERROR] Configurar driver: {str(e)}")
            return False
    
    def login(self):
        """Iniciar sesión en el portal con múltiples métodos"""
        max_intentos = 3
        
        for intento in range(max_intentos):
            try:
                print(f"[LOGIN] Intentando login {intento+1}/{max_intentos}...")
                
                # PASO 1: Navegar a la página de no autorizado
                self.driver.get("https://proveedoresmanuelita.egixia.app/security.gamownnotauthorized.aspx")
                time.sleep(5)
                
                wait = WebDriverWait(self.driver, 30)
                
                # PASO 2: Hacer clic en "Volver al Login"
                try:
                    volver_login = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Volver al Login')]")))
                    print(f"[DEBUG] Click en 'Volver al Login'...")
                    volver_login.click()
                    time.sleep(5)  # Esperar a que cargue la página de login
                    
                    # Esperar a que la URL cambie
                    WebDriverWait(self.driver, 15).until(
                        lambda driver: 'login' in driver.current_url.lower()
                    )
                    print(f"[DEBUG] URL cambió a: {self.driver.current_url}")
                    time.sleep(3)  # Esperar que carguen los elementos
                    
                except Exception as e:
                    print(f"[DEBUG] Error clic en Volver al Login: {str(e)[:50]}")
                    # Intentar con JavaScript
                    try:
                        links = self.driver.find_elements(By.TAG_NAME, "a")
                        for l in links:
                            if "volver" in l.text.lower() and "login" in l.text.lower():
                                print(f"[DEBUG] Click en link alternativo...")
                                l.click()
                                time.sleep(5)
                                break
                    except:
                        pass
                
                # PASO 3: Llenar formulario
                username = None
                password = None
                
                # Intentar por ID
                try:
                    username = wait.until(EC.presence_of_element_located((By.ID, "vUSERNAME")))
                    password = wait.until(EC.presence_of_element_located((By.ID, "vVALOR")))
                    print(f"[DEBUG] Campos encontrados por ID")
                except:
                    # Buscar manualmente
                    try:
                        inputs_all = self.driver.find_elements(By.TAG_NAME, "input")
                        for inp in inputs_all:
                            input_type = inp.get_attribute("type")
                            input_id = inp.get_attribute("id")
                            if input_type == "text" and (not input_id or "GXState" not in input_id):
                                username = inp
                            elif input_type == "password":
                                password = inp
                        print(f"[DEBUG] Campos buscados manualmente: {len(inputs_all)} inputs")
                    except Exception as e:
                        print(f"[DEBUG] Error buscando manualmente: {str(e)[:50]}")
                
                if not username or not password:
                    print(f"[ERROR] No se encontraron campos de login")
                    # Debug
                    inputs_debug = self.driver.find_elements(By.TAG_NAME, "input")
                    print(f"[DEBUG] Total inputs: {len(inputs_debug)}")
                    for i, inp in enumerate(inputs_debug[:10]):  # Solo mostrar los primeros 10
                        print(f"[DEBUG] Input {i}: type={inp.get_attribute('type')}, id={inp.get_attribute('id')}")
                    continue
                
                print(f"[DEBUG] Username encontrado: {username.get_attribute('id')}, Password encontrado: {password.get_attribute('id')}")
                
                # Llenar formulario con send_keys y eventos nativos
                username_val = "auditoria.comercial@agroparts.co"
                password_val = "Agroparts2029*"
                
                try:
                    username.clear()
                    username.send_keys(username_val)
                    time.sleep(0.5)
                    password.clear()
                    password.send_keys(password_val)
                    time.sleep(0.5)
                except Exception as e_fill:
                    print(f"[DEBUG] Fallback llenado con JS: {e_fill}")
                    self.driver.execute_script(f"document.getElementById('vUSERNAME').value = '{username_val}';")
                    self.driver.execute_script(f"document.getElementById('vVALOR').value = '{password_val}';")
                    self.driver.execute_script("document.getElementById('vUSERNAME').dispatchEvent(new Event('change', { bubbles: true }));")
                    self.driver.execute_script("document.getElementById('vVALOR').dispatchEvent(new Event('change', { bubbles: true }));")
                
                time.sleep(1)
                
                # Enviar login - Botón ENTRAR con ID ENTRAR
                try:
                    login_btn = wait.until(EC.element_to_be_clickable((By.ID, "ENTRAR")))
                    print(f"[DEBUG] Botón ENTRAR encontrado por ID")
                    
                    try:
                        login_btn.click()
                        print("[DEBUG] Click normal exitoso")
                    except Exception as e1:
                        print(f"[DEBUG] Click normal falló: {str(e1)}")
                        self.driver.execute_script("arguments[0].click();", login_btn)
                except Exception as e:
                    print(f"[DEBUG] Error encontrando botón ENTRAR por ID: {str(e)}")
                    try:
                        login_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='Entrar']")))
                        login_btn.click()
                    except Exception as e2:
                        self.driver.execute_script("document.getElementById('ENTRAR').click();")
                
                print("[LOGIN] Esperando respuesta del portal (hasta 35 segundos)...")
                
                # Esperar a que la URL cambie fuera de security.login
                t_espera_inicio = time.time()
                login_ok = False
                while time.time() - t_espera_inicio < 35:
                    current_url = self.driver.current_url.lower()
                    if "security.login" not in current_url and "gamownnotauthorized" not in current_url:
                        login_ok = True
                        print(f"[OK] Redirección exitosa tras {int(time.time() - t_espera_inicio)}s: {self.driver.current_url}")
                        break
                    time.sleep(2)
                
                current_url = self.driver.current_url
                print(f"[DEBUG] URL después de login: {current_url}")
                
                # Verificar que se logueó correctamente
                if login_ok:
                    print("[OK] Login exitoso")
                    
                    # Navegar a Negociaciones -> Participar en Procesos
                    try:
                        time.sleep(2)
                        self.driver.get("https://proveedoresmanuelita.egixia.app/negotiation.wwparticipacionenprocesos.aspx")
                        time.sleep(3)
                        print("[OK] Navegación directa a Participación en Procesos completada")
                        return True
                    except Exception as e:
                        print(f"[ADVERTENCIA] Error navegando a procesos: {str(e)}")
                        return True
                else:
                    print(f"[ERROR] Login fallido en intento {intento+1}")
                    
            except Exception as e:
                print(f"[ERROR] Login intento {intento+1}: {str(e)}")
                
        return False
    
    def procesar_con_deepseek(self, excel_path):
        """Procesar Excel usando DeepSeek API para mejorar extracción"""
        print("=== EXTRACTOR CON DEEPSEEK API ===")
        
        try:
            # Cargar Excel
            if not self.cargar_excel(excel_path):
                return False
            
            # Validar Excel
            if not self.validar_excel():
                print("No se encontraron registros válidos")
                return False
            
            # Configurar driver y login
            if not self.configurar_driver():
                return False
            
            if not self.login():
                return False
            
            # Analizar estructura de la página con DeepSeek
            print("\n[ANALIZANDO] Analizando estructura del portal con DeepSeek...")
            estructura = self.analizar_estructura_pagina(
                "https://proveedoresmanuelita.egixia.app/negotiation.wwparticipacionenprocesos.aspx",
                "Página de Procesos"
            )
            
            # Procesar cada proceso
            total_procesos = len(self.procesos_a_procesar)
            print(f"\n[PROCESANDO] Procesando {total_procesos} procesos válidos...")
            
            # Contadores para estadísticas
            exitosos = 0
            fallidos = 0
            
            for i, proceso in enumerate(self.procesos_a_procesar):  # Procesar todos los procesos válidos
                try:
                    proceso_id = proceso['numero_proceso']
                    print(f"\n=== Proceso {i+1}/{total_procesos} - ID: {proceso_id} ===")
                    print(f"[PROGRESO] {exitosos} exitosos, {fallidos} fallidos")
                    
                    # Extraer datos completos usando DeepSeek
                    datos_deepseek = self.extraer_cantidad_correcta(proceso_id)
                    
                    if datos_deepseek:
                        resultado = {
                            'index': proceso.get('index', i),
                            'numero_proceso': proceso_id,
                            'cantidad': datos_deepseek.get('cantidad', '1'),
                            'und_medida': datos_deepseek.get('und_medida', 'UN'),
                            'codigo': datos_deepseek.get('codigo', ''),
                            'descripcion_corta': datos_deepseek.get('descripcion_corta', ''),
                            'descripcion_larga': datos_deepseek.get('descripcion_larga', ''),
                            'fecha_entrega': datos_deepseek.get('fecha_entrega', ''),
                            'lugar_entrega': datos_deepseek.get('lugar_entrega', ''),
                            'observaciones': datos_deepseek.get('observaciones', ''),
                            'confianza': datos_deepseek.get('confianza', 'baja'),
                            'datos_excel': proceso['datos_completos']
                        }
                        
                        self.resultados_finales.append(resultado)
                        exitosos += 1
                        
                        print(f"[OK] Proceso {proceso_id} - Cantidad: {resultado['cantidad']} {resultado['und_medida']}")
                        if resultado['descripcion_corta']:
                            print(f"  Descripción: {resultado['descripcion_corta'][:60]}...")
                    else:
                        fallidos += 1
                        print(f"[ERROR] No se pudieron extraer datos del proceso {proceso_id}")
                    
                    # Pausa entre procesos para no sobrecargar el sistema
                    time.sleep(1.5)
                    
                except Exception as e:
                    fallidos += 1
                    print(f"[ERROR] Procesando proceso {i+1}: {str(e)}")
                    continue
            
            # Mostrar estadísticas finales
            print(f"\n[ESTADÍSTICAS FINALES]")
            print(f"Total procesos válidos: {total_procesos}")
            print(f"Procesos exitosos: {exitosos}")
            print(f"Procesos fallidos: {fallidos}")
            print(f"Tasa de éxito: {(exitosos/total_procesos*100):.1f}%")
            
            # Crear Excel final
            if self.resultados_finales:
                return self.crear_excel_final_deepseek()
            else:
                print(f"[ERROR] No se generaron resultados")
                return None
            
        except Exception as e:
            print(f"[ERROR] Grave: {str(e)}")
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
        
        print("\n=== PROCESO COMPLETADO ===")
    
    def cargar_excel(self, ruta_excel):
        """Cargar archivo Excel"""
        try:
            print(f"[ARCHIVO] Cargando Excel: {ruta_excel}")
            
            if not os.path.exists(ruta_excel):
                print(f"[ERROR] El archivo no existe: {ruta_excel}")
                return False
            
            self.datos_excel = pd.read_excel(ruta_excel)
            self.excel_path = ruta_excel
            
            print(f"[OK] Excel cargado: {len(self.datos_excel)} registros")
            print(f"[COLUMNAS] {list(self.datos_excel.columns)}")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Cargando Excel: {str(e)}")
            return False
    
    def validar_excel(self):
        """Validar registros con campos incompletos (desc larga, und, can o codigo vacíos)"""
        try:
            print("\n[VALIDANDO] Validando registros con campos faltantes...")
            
            registros_validos = []
            
            for index, row in self.datos_excel.iterrows():
                try:
                    # Leer los campos que pueden estar incompletos
                    desc_larga = str(row.get('desc larga', '')).strip()
                    und = str(row.get('und', '')).strip()
                    can = str(row.get('can', '')).strip()
                    codigo = str(row.get('codigo', '')).strip()
                    
                    # Considerar vacío si el valor es nan, None, '', 'nan' o 'None'
                    def esta_vacio(valor):
                        return valor in ('', 'nan', 'None', 'NaN') or valor is None
                    
                    # Procesar si alguno de los campos clave está vacío o incompleto
                    if esta_vacio(desc_larga) or esta_vacio(und) or esta_vacio(can) or esta_vacio(codigo):
                        numero_proceso = str(row.get('N° PROCESO', '')).strip()
                        if numero_proceso and numero_proceso not in ('', 'nan', 'None'):
                            registro = {
                                'index': index,
                                'numero_proceso': numero_proceso,
                                'datos_completos': row.to_dict()
                            }
                            registros_validos.append(registro)
                        
                except Exception as e:
                    continue
            
            self.procesos_a_procesar = registros_validos
            print(f"[OK] Registros con campos incompletos encontrados: {len(registros_validos)}")
            
            return len(registros_validos) > 0
            
        except Exception as e:
            print(f"[ERROR] Validando Excel: {str(e)}")
            return False
    
    def crear_excel_final_deepseek(self):
        """Crear Excel final con datos de DeepSeek - mantiene columnas del Excel de entrada"""
        try:
            print("\n[CREANDO] Creando Excel final con datos completos...")
            
            datos_finales = []
            
            for resultado in self.resultados_finales:
                datos_excel = resultado['datos_excel']
                
                # Descripción larga extraída del portal; fallback al campo NOMBRE original
                desc_larga = resultado.get('descripcion_larga', '')
                if not desc_larga:
                    desc_larga = str(datos_excel.get('desc larga', '') or datos_excel.get('NOMBRE', ''))
                
                # Unidad de medida: usar la extraída o conservar la original
                und = resultado.get('und_medida', '')
                if not und or und == 'UN':
                    und_original = str(datos_excel.get('und', '')).strip()
                    if und_original and und_original not in ('', 'nan', 'None'):
                        und = und_original
                    else:
                        und = resultado.get('und_medida', 'UN')
                
                # Cantidad: usar la extraída o conservar la original
                can = resultado.get('cantidad', '')
                if not can:
                    can_original = str(datos_excel.get('can', '')).strip()
                    if can_original and can_original not in ('', 'nan', 'None'):
                        can = can_original
                
                # Código: usar el extraído o conservar el original
                codigo = resultado.get('codigo', '')
                if not codigo:
                    codigo_original = str(datos_excel.get('codigo', '')).strip()
                    if codigo_original and codigo_original not in ('', 'nan', 'None'):
                        codigo = codigo_original
                
                fila = {
                    'EMPRESA COMPRADORA': datos_excel.get('EMPRESA COMPRADORA', ''),
                    'N° PROCESO': resultado['numero_proceso'],
                    'codigo': codigo,
                    'ESTADO PROCESO': datos_excel.get('ESTADO PROCESO', ''),
                    'ESTADO PARTICIPACIÓN': datos_excel.get('ESTADO PARTICIPACIÓN', ''),
                    'COMPRADOR': datos_excel.get('COMPRADOR', ''),
                    'NOMBRE': datos_excel.get('NOMBRE', ''),
                    'desc larga': desc_larga,
                    'und': und,
                    'can': can,
                    'FECHA INICIO': datos_excel.get('FECHA INICIO', ''),
                    'HORA INICIO': datos_excel.get('HORA INICIO', ''),
                    'FECHA FIN': datos_excel.get('FECHA FIN', ''),
                    'HORA FIN': datos_excel.get('HORA FIN', ''),
                    'venta': datos_excel.get('venta', '')
                }
                
                datos_finales.append(fila)
            
            # Si se cargó un Excel original, actualizar directamente sobre él para conservar todas las filas
            if self.datos_excel is not None and not self.datos_excel.empty:
                df = self.datos_excel.copy()
                for col in ['codigo', 'desc larga', 'und', 'can']:
                    if col not in df.columns:
                        df[col] = ''
                    else:
                        df[col] = df[col].astype(object)
                
                # Mapear resultados por índice y por N° PROCESO
                resultados_dict = {}
                for r in self.resultados_finales:
                    proc_id = str(r['numero_proceso']).strip()
                    resultados_dict[proc_id] = r
                    if 'index' in r:
                        resultados_dict[f"idx_{r['index']}"] = r
                
                for idx, row in df.iterrows():
                    proc_id = str(row.get('N° PROCESO', '')).strip()
                    res = resultados_dict.get(f"idx_{idx}") or resultados_dict.get(proc_id)
                    if res:
                        if res.get('codigo'):
                            df.at[idx, 'codigo'] = res['codigo']
                        if res.get('descripcion_larga'):
                            df.at[idx, 'desc larga'] = res['descripcion_larga']
                        if res.get('und_medida'):
                            df.at[idx, 'und'] = res['und_medida']
                        if res.get('cantidad'):
                            df.at[idx, 'can'] = res['cantidad']
            else:
                df = pd.DataFrame(datos_finales)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            excel_path = f"c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION\\resultado_deepseek_{timestamp}.xlsx"
            
            df.to_excel(excel_path, index=False, engine='openpyxl')
            
            print(f"[OK] Excel final creado: {excel_path}")
            print(f"[REGISTROS] Total: {len(df)}")
            print(f"[COLUMNAS] {list(df.columns)}")
            
            # Mostrar resumen detallado
            print("\n=== RESUMEN DE EXTRACCIÓN ===")
            for i, row in df.iterrows():
                print(f"\nProceso {row['N° PROCESO']}:")
                print(f"  Cantidad: {row['can']} {row['und']}")
                print(f"  Código: {row['codigo']}")
                desc_preview = str(row['desc larga'])[:60] if row['desc larga'] else 'N/A'
                print(f"  Desc. larga: {desc_preview}...")
            
            return excel_path
            
        except Exception as e:
            print(f"[ERROR] Creando Excel: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def cargar_excel_usuario(self, ruta_excel):
        """Cargar Excel proporcionado por el usuario con el nuevo formato de columnas"""
        try:
            print(f"[ARCHIVO] Cargando Excel del usuario: {ruta_excel}")
            
            if not os.path.exists(ruta_excel):
                print(f"[ERROR] El archivo no existe: {ruta_excel}")
                return False
            
            self.datos_excel = pd.read_excel(ruta_excel)
            self.excel_path = ruta_excel
            
            # Asegurarse de que las columnas esperadas existen (con tolerancia a mayúsculas/minúsculas)
            columnas_esperadas = [
                'EMPRESA COMPRADORA', 'N° PROCESO', 'codigo', 'ESTADO PROCESO',
                'ESTADO PARTICIPACIÓN', 'COMPRADOR', 'NOMBRE', 'desc larga',
                'und', 'can', 'FECHA INICIO', 'HORA INICIO', 'FECHA FIN', 'HORA FIN', 'venta'
            ]
            columnas_presentes = list(self.datos_excel.columns)
            print(f"[COLUMNAS DETECTADAS] {columnas_presentes}")
            
            faltantes = [c for c in columnas_esperadas if c not in columnas_presentes]
            if faltantes:
                print(f"[WARNING] Columnas no encontradas en el Excel: {faltantes}")
                print(f"[INFO] Se procesará igualmente con las columnas disponibles")
            
            print(f"[OK] Excel del usuario cargado: {len(self.datos_excel)} registros")
            return True
            
        except Exception as e:
            print(f"[ERROR] Cargando Excel del usuario: {str(e)}")
            return False

    def procesar_excel_usuario(self, ruta_excel):
        """Flujo completo: carga Excel del usuario, valida, hace login y extrae datos faltantes"""
        print("=== EXTRACTOR CON EXCEL DEL USUARIO ===")
        
        try:
            # Cargar Excel del usuario
            if not self.cargar_excel_usuario(ruta_excel):
                return False
            
            # Validar registros con campos incompletos
            if not self.validar_excel():
                print("No se encontraron registros con campos incompletos")
                return False
            
            # Configurar driver y login
            if not self.configurar_driver():
                return False
            
            if not self.login():
                return False
            
            # Procesar cada proceso
            total_procesos = len(self.procesos_a_procesar)
            print(f"\n[PROCESANDO] Procesando {total_procesos} procesos con campos incompletos...")
            
            exitosos = 0
            fallidos = 0
            
            for i, proceso in enumerate(self.procesos_a_procesar):
                try:
                    proceso_id = proceso['numero_proceso']
                    print(f"\n=== Proceso {i+1}/{total_procesos} - ID: {proceso_id} ===")
                    print(f"[PROGRESO] {exitosos} exitosos, {fallidos} fallidos")
                    
                    datos_deepseek = self.extraer_cantidad_correcta(proceso_id)
                    
                    if datos_deepseek:
                        resultado = {
                            'index': proceso.get('index', i),
                            'numero_proceso': proceso_id,
                            'cantidad': datos_deepseek.get('cantidad', ''),
                            'und_medida': datos_deepseek.get('und_medida', ''),
                            'codigo': datos_deepseek.get('codigo', ''),
                            'descripcion_corta': datos_deepseek.get('descripcion_corta', ''),
                            'descripcion_larga': datos_deepseek.get('descripcion_larga', ''),
                            'fecha_entrega': datos_deepseek.get('fecha_entrega', ''),
                            'lugar_entrega': datos_deepseek.get('lugar_entrega', ''),
                            'observaciones': datos_deepseek.get('observaciones', ''),
                            'confianza': datos_deepseek.get('confianza', 'baja'),
                            'datos_excel': proceso['datos_completos']
                        }
                        self.resultados_finales.append(resultado)
                        exitosos += 1
                        print(f"[OK] Proceso {proceso_id} - can: {resultado['cantidad']} und: {resultado['und_medida']}")
                    else:
                        fallidos += 1
                        print(f"[ERROR] No se pudieron extraer datos del proceso {proceso_id}")
                    
                    time.sleep(1.5)
                    
                except Exception as e:
                    fallidos += 1
                    print(f"[ERROR] Procesando proceso {i+1}: {str(e)}")
                    continue
            
            print(f"\n[ESTADÍSTICAS FINALES]")
            print(f"Total procesos con campos incompletos: {total_procesos}")
            print(f"Procesos exitosos: {exitosos}")
            print(f"Procesos fallidos: {fallidos}")
            
            if self.resultados_finales:
                return self.crear_excel_final_deepseek()
            else:
                print(f"[ERROR] No se generaron resultados")
                return None
            
        except Exception as e:
            print(f"[ERROR] Grave: {str(e)}")
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
        
        print("\n=== PROCESO COMPLETADO ===")

if __name__ == "__main__":
    extractor = ExtractorDeepSeekAPI()
    
    # PASO 1: Configurar driver y hacer login
    if not extractor.configurar_driver():
        print("[ERROR] No se pudo configurar el driver")
        exit(1)
    
    if not extractor.login():
        print("[ERROR] No se pudo hacer login")
        exit(1)
    
    # PASO 2: Descargar Excel actualizado del portal
    ruta_excel = extractor.descargar_excel_portal()
    
    # PASO 3: Procesar con DeepSeek
    extractor.procesar_con_deepseek(ruta_excel)
