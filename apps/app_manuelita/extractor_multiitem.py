"""
Extensión del extractor para solicitudes con VARIOS ITEMS (tabla QueryViewer / oatgrid, paginada).
No modifica extractor_deepseek_api.py: lo hereda y sobreescribe solo la extracción del detalle.

- Procesos normales (tabla Gridauxarticulos): usa la extracción original.
- Procesos multi-item (tabla oatgrid con columnas Num., Código, Grupo, Nombre, Cantidad, Und medida,
  Entrega, Más Info.): recorre TODAS las páginas y guarda todos los items.
  El item 1 llena la fila del proceso; los demás quedan en self.items_extra[proceso] y la interfaz
  los agrega como filas nuevas (verdes) bajo el mismo N° PROCESO.
- DeepSeek se usa para validar la lectura de la tabla (si la API no responde, se informa y se
  continúa con la lectura directa de la tabla, que es exacta).
"""
import json
import os
import re
import time

from selenium.webdriver.common.by import By

from extractor_deepseek_api import ExtractorDeepSeekAPI

JS_LEER_TABLA = """
const t = document.querySelector('table.oatgrid');
if (!t) return null;
const heads = Array.from(t.querySelectorAll('thead td')).map(td => td.getAttribute('title_v') || td.innerText.trim());
const rows = Array.from(t.querySelectorAll('tbody tr')).map(tr =>
    Array.from(tr.querySelectorAll('td')).map(td => td.getAttribute('title') || td.innerText.trim()));
return {heads: heads, rows: rows};
"""


def _limpiar(texto):
    t = str(texto or '').replace('\xa0', ' ')
    t = re.sub(r'\s+', ' ', t).strip()
    return re.sub(r'^M[ÁA]S INFO:\s*', '', t)


def _num(texto):
    t = str(texto or '').strip().replace('.', '').replace(',', '.') if ',' in str(texto) else str(texto or '').strip()
    try:
        v = float(t)
        return str(int(v)) if v == int(v) else str(v)
    except ValueError:
        return ''


class ExtractorMultiItem(ExtractorDeepSeekAPI):
    def __init__(self, *args, **kwargs):
        # La API key de DeepSeek se toma de configuracion.json (api.deepseek_key)
        if not args and 'api_key' not in kwargs:
            try:
                ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'configuracion.json')
                with open(ruta, encoding='utf-8') as f:
                    kwargs['api_key'] = json.load(f)['api']['deepseek_key']
            except Exception:
                pass
        super().__init__(*args, **kwargs)
        self.items_extra = {}      # proceso -> lista de items (del 2 en adelante)
        self.items_todos = {}      # proceso -> todos los items
        self.validacion_ds = {}    # proceso -> texto de validación

    # ---------- lectura de la tabla oatgrid ----------
    def _hay_oatgrid(self, espera=12):
        fin = time.time() + espera
        while time.time() < fin:
            if self.driver.find_elements(By.CSS_SELECTOR, 'table.oatgrid'):
                return True
            # si ya cargó la tabla normal de artículos, no esperar más
            filas = self.driver.find_elements(
                By.XPATH, "//table[contains(@id,'Gridauxarticulos')]//tr[td]")
            if filas:
                return False
            time.sleep(1)
        return False

    def _leer_pagina(self):
        data = self.driver.execute_script(JS_LEER_TABLA)
        if not data:
            return []
        heads = [_limpiar(h).lower() for h in data['heads']]

        def idx(*claves):
            for i, h in enumerate(heads):
                if any(c in h for c in claves):
                    return i
            return None

        ix = {'num': idx('num'), 'codigo': idx('código', 'codigo'), 'nombre': idx('nombre'),
              'can': idx('cantidad'), 'und': idx('und', 'medida'), 'info': idx('más info', 'mas info')}
        items = []
        for fila in data['rows']:
            def g(k):
                i = ix[k]
                return fila[i] if i is not None and i < len(fila) else ''
            items.append({
                'num': _limpiar(g('num')),
                'codigo': _limpiar(g('codigo')),
                'nombre': _limpiar(g('nombre')),
                'cantidad': _num(g('can')),
                'und_medida': _limpiar(g('und')),
                'descripcion_larga': _limpiar(g('info')),
            })
        return items

    def _total_paginas(self):
        try:
            t = self.driver.find_element(By.ID, 'tablePagination_totalPages').text
            return int(re.sub(r'\D', '', t) or 1)
        except Exception:
            return 1

    def _leer_todas_paginas(self):
        # subir filas por página al máximo (20) para reducir páginas
        try:
            sel = self.driver.find_element(By.CSS_SELECTOR, "select[id$='tablePagination_rowsPerPage']")
            self.driver.execute_script(
                "arguments[0].value='20'; arguments[0].dispatchEvent(new Event('change',{bubbles:true}));", sel)
            time.sleep(2)
        except Exception:
            pass
        total = self._total_paginas()
        todos, pagina_previa = [], None
        for pagina in range(1, total + 1):
            # Los items repetidos (mismo código) se conservan TODOS: cada fila del portal es un item.
            # Solo se descarta una página idéntica a la anterior (si el paginador no avanzó).
            items_pag = self._leer_pagina()
            firma = [(i['num'], i['codigo'], i['cantidad'], i['descripcion_larga']) for i in items_pag]
            if firma != pagina_previa:
                todos.extend(items_pag)
            pagina_previa = firma
            if pagina < total:
                try:
                    sig = self.driver.find_element(By.ID, 'tablePagination_nextPage')
                    actual = self.driver.find_element(By.ID, 'tablePagination_currPage')
                    antes = actual.get_attribute('value')
                    self.driver.execute_script("arguments[0].click();", sig)
                    for _ in range(12):
                        time.sleep(0.8)
                        ahora = self.driver.find_element(By.ID, 'tablePagination_currPage').get_attribute('value')
                        if ahora != antes:
                            time.sleep(0.8)
                            break
                except Exception as e:
                    print(f"[WARNING] No se pudo pasar de página: {e}")
                    break
        return todos

    # ---------- validación con DeepSeek ----------
    def _validar_con_deepseek(self, proceso_id, items):
        try:
            prompt = (
                "Valida estos items extraídos de una tabla de solicitud de cotización. "
                "Responde SOLO JSON: {\"valido\": true/false, \"observaciones\": \"...\"}. "
                "Es inválido si hay cantidades vacías, códigos que no sean numéricos o descripciones vacías.\n"
                + json.dumps(items, ensure_ascii=False)[:6000])
            r = self.consultar_deepseek(prompt)
            if isinstance(r, dict):
                return f"valido={r.get('valido')} {r.get('observaciones', '')}".strip()
        except Exception as e:
            return f"DeepSeek no disponible: {str(e)[:60]}"
        return "DeepSeek no respondió (¿saldo/API?); validación local aplicada"

    # ---------- punto de entrada que usa procesar_con_deepseek ----------
    def extraer_cantidad_correcta(self, proceso_id, html_detalle=None):
        if not html_detalle:
            if not self.navegar_a_detalle(proceso_id):
                return None
        if self._hay_oatgrid():
            items = self._leer_todas_paginas()
            items = [i for i in items if i['codigo'] and i['cantidad']]
            if items:
                pid = str(proceso_id).strip()
                self.items_todos[pid] = items
                self.items_extra[pid] = items[1:]
                self.validacion_ds[pid] = self._validar_con_deepseek(pid, items)
                print(f"[MULTI-ITEM] Proceso {pid}: {len(items)} items. {self.validacion_ds[pid]}")
                self.tomar_captura_tabla(pid)
                p = items[0]
                return {
                    'cantidad': p['cantidad'], 'und_medida': p['und_medida'] or 'UN',
                    'codigo': p['codigo'], 'descripcion_corta': p['nombre'],
                    'descripcion_larga': p['descripcion_larga'] or p['nombre'],
                    'fecha_entrega': '', 'lugar_entrega': '', 'observaciones': '', 'confianza': 'alta',
                }
        # proceso normal: extracción original (sin volver a navegar)
        datos = super().extraer_cantidad_correcta(proceso_id, html_detalle=self.driver.page_source)
        if datos:
            completa = self._expandir_ver_mas()
            if completa:
                print(f"[VER-MAS] Proceso {proceso_id}: descripción completa ({len(completa)} caracteres)")
                datos['descripcion_larga'] = completa
        return datos

    # ---------- botón "Ver mas" (descripciones truncadas) ----------
    def _limpiar_texto_completo(self, texto):
        t = re.sub(r'\s+', ' ', str(texto or '').replace('\xa0', ' ')).strip()
        t = re.sub(r'^M[ÁA]S INFO:\s*', '', t, flags=re.I)
        # Si el portal duplica "versión corta truncada ***** versión completa", conservar solo la completa
        partes = [p.strip() for p in re.split(r'\*{5,}', t) if p.strip()]
        if len(partes) == 2:
            p0, p1 = partes[0].lower(), partes[1].lower()
            muestra = p0[:min(50, len(p0))]
            if muestra and p1.startswith(muestra) and len(p1) > len(p0):
                return partes[1]
        return t

    def _expandir_ver_mas(self):
        """Obtiene la descripción completa cuando el portal muestra '... Ver mas' (span oculto o modal iframe)."""
        try:
            # 1) Revisar si existe el span oculto con la información adicional completa en el DOM
            texto_span = self.driver.execute_script("""
                const spans = document.querySelectorAll("span[id*='vPROCESOARTICULOINFORMACIONADICIONAL_']");
                let mejor = '';
                spans.forEach(s => {
                    const t = (s.textContent || '').replace(/\\s+/g, ' ').trim();
                    if (t.length > mejor.length && !/ver\\s+m[aá]s\\s*$/i.test(t)) mejor = t;
                });
                return mejor;
            """) or ''

            links = self.driver.find_elements(
                By.XPATH, "//a[contains(translate(., 'VERMÁS', 'vermas'), 'ver mas')]")
            links = [l for l in links if l.is_displayed()]

            if texto_span and (not links or len(texto_span) >= len(links[0].text.strip())):
                return self._limpiar_texto_completo(texto_span)

            if not links:
                return ''

            # 2) Clic en "Ver mas" y lectura desde el iframe modal de GeneXus (gxp0_ifrm / wcmasinformacion)
            link = links[0]
            corto = re.sub(r'\s+', ' ', link.text.replace('\xa0', ' ')).strip()
            corto = re.sub(r'^M[ÁA]S INFO:\s*', '', corto, flags=re.I)
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", link)
            time.sleep(0.8)
            self.driver.execute_script("arguments[0].click();", link)
            time.sleep(2.5)

            texto = ''
            iframes = self.driver.find_elements(
                By.CSS_SELECTOR, "iframe[id^='gxp'], iframe[src*='wcmasinformacion'], iframe")
            for fr in iframes:
                try:
                    if not fr.is_displayed():
                        continue
                    self.driver.switch_to.frame(fr)
                    cand = self.driver.execute_script("""
                        let mejor = '';
                        document.querySelectorAll('span,p,div,td,textarea').forEach(el => {
                            if (el.children.length > 2) return;
                            const t = (el.innerText || el.value || '').replace(/\\s+/g, ' ').trim();
                            if (t.length > mejor.length) mejor = t;
                        });
                        return mejor || (document.body ? document.body.innerText : '');
                    """) or ''
                    self.driver.switch_to.default_content()
                    if len(cand.strip()) > len(texto):
                        texto = cand.strip()
                except Exception:
                    try:
                        self.driver.switch_to.default_content()
                    except Exception:
                        pass

            # Cerrar modal
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                for c in self.driver.find_elements(
                    By.CSS_SELECTOR, "[id*='_cls'],[class*='close'],[id*='close'],[id*='Close']"):
                    if c.is_displayed():
                        self.driver.execute_script("arguments[0].click();", c)
                        break
            except Exception:
                pass

            if texto and len(texto) > len(corto) - 10:
                return self._limpiar_texto_completo(texto)
            return ''
        except Exception as e:
            try:
                self.driver.switch_to.default_content()
            except Exception:
                pass
            print(f"[WARNING] No se pudo expandir 'Ver mas': {str(e)[:80]}")
            return ''
