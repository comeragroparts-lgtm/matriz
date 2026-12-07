"""Lee las solicitudes de Exiros guardadas en Word (.docx) y las agrega al Excel de control.

Cada licitación se escribe en una hoja nueva (copia del formato de "Control actual Exiros").

Uso:
    python leer_planos.py                      -> procesa todos los .docx de esta carpeta
    python leer_planos.py archivo1.docx ...    -> procesa solo los archivos indicados
    python leer_planos.py --excel otro.xlsx    -> usa otro Excel de destino

Si no se indica --excel, usa el único .xlsx de la carpeta que tenga la hoja "Control actual Exiros".
"""
import argparse
import html
import io
import json
import logging
import re
import shutil
import sys
from copy import copy, deepcopy
from datetime import date, datetime
from pathlib import Path

from urllib.parse import unquote

import docx
import openpyxl
from PIL import Image, ImageChops
from docx.oxml.ns import qn
from docx.shared import Cm
from docx.text.paragraph import Paragraph
from openpyxl.utils import column_index_from_string, get_column_letter

# Carpeta de trabajo (Excel, plantillas, SUPLOS...): la del .exe si está empaquetado, o la raíz del proyecto
CARPETA = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
if getattr(sys, "frozen", False):
    # Empaquetado: sys.executable está en dist/Lector de planos/_internal/Lector de planos.exe
    # Subir hasta encontrar templates/
    while CARPETA.name.lower() != "lector de planos" and CARPETA.parent != CARPETA:
        CARPETA = CARPETA.parent
    # Ahora CARPETA = dist/Lector de planos/
    # Pero templates está en dist/Lector de planos/_internal/templates/
    if (CARPETA / "_internal" / "templates").exists():
        CARPETA = CARPETA / "_internal"
elif CARPETA.name.upper() == "APP_EXIROS" and (CARPETA.parent.parent / "templates").exists():
    CARPETA = CARPETA.parent.parent  # Subir de apps/app_exiros/ a raíz
RESPALDOS = CARPETA / "apps" / "app_exiros" / "respaldos"
REPORTES = CARPETA / "apps" / "app_exiros" / "reportes"
LOGS = CARPETA / "logs"
SOLICITUDES = CARPETA / "apps" / "app_exiros" / "solicitudes"
PLANTILLA_SOLICITUD = CARPETA / "templates" / "Plantilla solicitud.docx"
CORREOS = CARPETA / "templates" / "correos_compradores.json"
HOJA = "Control actual Exiros"

log_debug = logging.getLogger("planos")


def configurar_debug(nombre="debug"):
    """Envía los mensajes de debug a logs/<nombre>.log y a la terminal (si hay terminal)."""
    if log_debug.handlers:
        return LOGS / f"{nombre}.log"
    LOGS.mkdir(parents=True, exist_ok=True)
    log_debug.setLevel(logging.DEBUG)
    formato = logging.Formatter("%(asctime)s [%(levelname)s] %(funcName)s: %(message)s", "%Y-%m-%d %H:%M:%S")
    archivo = logging.FileHandler(LOGS / f"{nombre}.log", encoding="utf-8")
    archivo.setFormatter(formato)
    log_debug.addHandler(archivo)
    if sys.stderr:
        consola = logging.StreamHandler()
        consola.setFormatter(formato)
        log_debug.addHandler(consola)
    return LOGS / f"{nombre}.log"


def corto(valor, n=80):
    texto = repr(valor)
    return texto if len(texto) <= n else texto[:n] + "…'"
FILA_MODELO = 2  # fila con el formato (letra, tamaño, bordes, alto) que deben copiar las filas nuevas
ULTIMA_COLUMNA = 27  # AA

COL = {
    "item": "A", "descarga": "B", "solicitud": "C", "licitacion": "D", "cliente": "E",
    "planta": "F", "nombre": "G", "fecha_cierre": "H", "hora_cierre": "I", "compromiso": "J",
    "comprador": "K", "descripcion_corta": "O", "descripcion_larga": "P",
    "marca": "S", "cantidad": "W", "unidad": "X",
}
# Columnas que no se llenan en las hojas nuevas: REFERENCE (L), MATERIAL (Q) y PRODUCT LINE (R)
NO_ESCRIBIR = {"L", "Q", "R"}


def texto_celda(celda):
    return celda.text.replace("\xa0", " ").strip()


def buscar(patron, texto, grupo=1):
    m = re.search(patron, texto, re.MULTILINE | re.IGNORECASE)
    return m.group(grupo).strip() if m else None


def numero(valor):
    if not valor:
        return None
    try:
        n = float(valor.replace(",", ""))
        return int(n) if n.is_integer() else n
    except ValueError:
        return valor


def fecha_us(valor):
    try:
        return datetime.strptime(valor, "%m/%d/%Y")
    except (TypeError, ValueError):
        return valor


class TextoPegado:
    """Contenido del plano pegado como texto (sustituto del Word)."""

    def __init__(self, texto, name="Texto pegado"):
        self.texto, self.name = texto, name


def leer_word(ruta):
    doc = docx.Document(ruta)
    parrafos = [p.text.replace("\xa0", " ").strip() for p in doc.paragraphs if p.text.strip()]
    filas = [[texto_celda(c) for c in f.cells] for tabla in doc.tables for f in tabla.rows]
    log_debug.debug("Word '%s': %d párrafos, %d tablas, %d filas de tabla", Path(ruta).name, len(parrafos),
                    len(doc.tables), len(filas))
    encabezado, items = analizar(parrafos, filas)
    encabezado["correo_comprador"] = correo_en_word(doc)
    return encabezado, items


def correo_en_word(doc):
    """Correo del comprador: enlace mailto del párrafo 'Buyer:' del Word."""
    for p in doc.paragraphs:
        if p.text.strip().lower().startswith("buyer"):
            for rid in p._p.xpath(".//w:hyperlink/@r:id"):
                destino = doc.part.rels[rid].target_ref
                if destino.lower().startswith("mailto:"):
                    correo = unquote(destino[7:]).strip()
                    log_debug.debug("Correo del comprador en el Word: %s", correo)
                    return correo
    return None


def correos_compradores():
    try:
        return json.loads(CORREOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def correo_de(comprador, correo=None):
    """Devuelve el correo del comprador; si viene en el plano lo guarda para usarlo con textos pegados."""
    if not comprador:
        return correo
    correos = correos_compradores()
    clave = comprador.strip().upper()
    if correo and correos.get(clave) != correo:
        correos[clave] = correo
        CORREOS.parent.mkdir(exist_ok=True)
        CORREOS.write_text(json.dumps(correos, ensure_ascii=False, indent=2), encoding="utf-8")
        log_debug.debug("Correo guardado para '%s': %s", clave, correo)
    return correo or correos.get(clave)


def fijar_valor(parrafo, etiqueta, valor):
    """Deja la etiqueta del párrafo (ej. 'START DATE: ') y pone el valor en el run siguiente, con su mismo formato.
    Devuelve el elemento donde quedó el valor."""
    elementos = parrafo._p.xpath("./w:r | ./w:hyperlink")
    acumulado = ""
    for k, elem in enumerate(elementos):
        textos = elem.xpath(".//w:t")
        acumulado += "".join(t.text or "" for t in textos)
        if len(acumulado) >= len(etiqueta):
            sobra = len(acumulado) - len(etiqueta)
            if sobra and textos:
                textos[-1].text = textos[-1].text[:len(textos[-1].text) - sobra]
                textos[-1].set(qn("xml:space"), "preserve")
            destino = elementos[k + 1] if k + 1 < len(elementos) else None
            if destino is None:
                nuevo = deepcopy(elem if elem.tag == qn("w:r") else elem.xpath(".//w:r")[-1])
                elem.addnext(nuevo)
                destino = nuevo
            t_destino = destino.xpath(".//w:t")
            t_destino[0].text = valor
            t_destino[0].set(qn("xml:space"), "preserve")
            for t in t_destino[1:]:
                t.getparent().remove(t)
            for resto in elementos[elementos.index(destino) + 1:] if destino in elementos else []:
                resto.getparent().remove(resto)
            return destino
    log_debug.warning("No se encontró la etiqueta %r en el párrafo %r", etiqueta, parrafo.text)
    return None


ANCHO_IMAGEN = Cm(15.59)  # mismo ancho de las imágenes pegadas a mano en los Word de ejemplo


def insertar_imagenes(doc, imagenes):
    """Pone cada imagen en su propio párrafo debajo de los textos (después de 'Buyer' y una línea en blanco,
    o después de la última imagen que ya tenga el Word), con el ancho de la página."""
    parrafos = doc.paragraphs
    con_imagen = [i for i, p in enumerate(parrafos) if p._p.xpath(".//w:drawing")]
    buyer = next((i for i, p in enumerate(parrafos) if p.text.strip().lower().startswith("buyer")), None)
    if con_imagen:
        inicio = con_imagen[-1] + 1
    elif buyer is not None:
        inicio = buyer + 2
    else:
        inicio = len(parrafos)
    anterior = parrafos[inicio - 1] if 0 < inicio <= len(parrafos) else parrafos[-1]
    for imagen in imagenes:
        libre = next((p for p in doc.paragraphs[inicio:inicio + 1]
                      if not p.text.strip() and not p._p.xpath(".//w:drawing")), None)
        if libre is None:
            nuevo = deepcopy(anterior._p)
            for hijo in list(nuevo):
                if hijo.tag != qn("w:pPr"):
                    nuevo.remove(hijo)
            anterior._p.addnext(nuevo)
            libre = Paragraph(nuevo, anterior._parent)
        libre.add_run().add_picture(str(imagen), width=ANCHO_IMAGEN)
        log_debug.debug("Imagen '%s' insertada en el párrafo %d", imagen, inicio)
        anterior, inicio = libre, inicio + 1


def imagenes_en_word(destino):
    """Imágenes (PIL) que ya tiene el Word; si no se puede abrir, lista vacía."""
    try:
        doc = docx.Document(destino)
    except Exception:
        return []
    resultado = []
    for shape in doc.inline_shapes:
        try:
            blip = shape._inline.xpath(".//a:blip")
            if not blip:
                continue
            rel = doc.part.rels[blip[0].get(qn("r:embed"))]
            resultado.append(Image.open(io.BytesIO(rel.target_part.blob)).convert("RGB"))
        except Exception:
            log_debug.debug("No se pudo leer una imagen del Word %s", destino, exc_info=True)
            continue
    return resultado


def misma_imagen(a, b):
    return a.size == b.size and ImageChops.difference(a, b).getbbox() is None


def agregar_imagenes_word(destino, imagenes):
    """Agrega a un Word de solicitud existente las imágenes que todavía no tenga (debajo de las que ya tiene).
    Una imagen se considera ya puesta si es igual píxel por píxel a una que el Word ya trae."""
    ya_puestas = imagenes_en_word(destino)
    pendientes = []
    for imagen in imagenes:
        try:
            nueva = Image.open(imagen).convert("RGB")
        except Exception:
            pendientes.append(imagen)
            continue
        if not any(misma_imagen(nueva, vieja) for vieja in ya_puestas):
            ya_puestas.append(nueva)
            pendientes.append(imagen)
    if not pendientes:
        return 0
    doc = docx.Document(destino)
    insertar_imagenes(doc, pendientes)
    doc.save(destino)
    return len(pendientes)


def generar_word_solicitud(encabezado, destino, plantilla=PLANTILLA_SOLICITUD, imagenes=()):
    """Crea el Word de la solicitud copiando la plantilla y cambiando solo los datos."""
    doc = docx.Document(plantilla)
    parrafos = [p for p in doc.paragraphs if p.text.strip()]
    cierre = " ".join(x for x in (encabezado.get("fecha_cierre"), encabezado.get("hora_cierre")) if x)
    valores = {
        "N° ": str(encabezado["licitacion"]),
        "START DATE: ": encabezado.get("solicitud") or "",
        "CLOSE DATE: ": cierre,
        "Buyer: ": encabezado.get("comprador") or "",
    }
    titulo = parrafos[0]
    runs = titulo.runs
    runs[0].text = encabezado.get("nombre") or ""
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    for p in parrafos[1:]:
        texto = p.text.replace("\xa0", " ")
        for etiqueta, valor in valores.items():
            if texto.upper().startswith(etiqueta.strip().upper()):
                elem = fijar_valor(p, etiqueta, valor)
                if etiqueta == "Buyer: " and elem is not None and elem.tag == qn("w:hyperlink"):
                    correo = encabezado.get("correo_comprador")
                    if correo:
                        doc.part.rels[elem.get(qn("r:id"))]._target = f"mailto:{correo}"
                    else:
                        log_debug.warning("Sin correo para '%s': el nombre queda sin enlace", valor)
                        for r in elem.xpath("./w:r"):
                            elem.addprevious(r)
                        elem.getparent().remove(elem)
    if imagenes:
        insertar_imagenes(doc, imagenes)
    SOLICITUDES.mkdir(parents=True, exist_ok=True)
    doc.save(destino)
    log_debug.debug("Word de solicitud generado: %s -> %s", destino, [p.text for p in parrafos])
    return destino


def leer_texto(texto):
    """Lee el plano pegado como texto (copiado del Word o de la página de Exiros; columnas separadas por tab)."""
    lineas = [l.replace("\xa0", " ").strip() for l in texto.replace("\r", "").split("\n")]
    parrafos = [l for l in lineas if l]
    filas = unir_filas_partidas([[c.strip() for c in l.split("\t")] for l in parrafos])
    log_debug.debug("Texto como plano: %d líneas no vacías, %d con tabs", len(parrafos),
                    sum("\t" in l for l in parrafos))
    return analizar(parrafos, filas)


def unir_filas_partidas(filas, maximo=8):
    """Al copiar de la página de Exiros, la fila del ítem queda repartida en varias líneas
    ('1  DESCRIPCIÓN  CLIENTE' / '0' / '0' / '2.0  UNIDAD  FECHA'). Las une hasta encontrar la fecha."""
    resultado, i = [], 0
    while i < len(filas):
        fila = filas[i]
        if re.fullmatch(r"\d+", fila[0]) and len(fila) > 1 and not any(FECHA.fullmatch(c) for c in fila):
            for j in range(i + 1, min(i + 1 + maximo, len(filas))):
                if any(FECHA.fullmatch(c) for c in filas[j]):
                    unida = [c for f in filas[i:j + 1] for c in f]
                    log_debug.debug("  líneas %d-%d unidas en una fila de ítem (copiado de la página): %s",
                                    i + 1, j + 1, corto(unida, 150))
                    resultado.append(unida)
                    i = j + 1
                    break
            else:
                resultado.append(fila)
                i += 1
            continue
        resultado.append(fila)
        i += 1
    return resultado


def leer_fuente(fuente):
    return leer_texto(fuente.texto) if isinstance(fuente, TextoPegado) else leer_word(fuente)


def leer_procesos(fuente):
    """Lista de (encabezado, items) de la fuente: filas copiadas del Excel (una o varias licitaciones) o un plano."""
    if isinstance(fuente, TextoPegado):
        lineas = fuente.texto.replace("\r", "").split("\n")
        log_debug.debug("'%s': %d caracteres, %d líneas. Primeras líneas: %s", fuente.name, len(fuente.texto),
                        len(lineas), [corto(l, 60) for l in lineas[:3]])
        procesos = leer_filas_excel(fuente.texto)
        if procesos:
            log_debug.debug("'%s' reconocido como FILAS DEL EXCEL: %d proceso(s)", fuente.name, len(procesos))
            return procesos
        log_debug.debug("'%s' no son filas del Excel; se intenta como PLANO de Exiros", fuente.name)
    resultado = leer_fuente(fuente)
    log_debug.debug("'%s' como plano: licitación=%s, %d ítem(s)", fuente.name, resultado[0]["licitacion"],
                    len(resultado[1]))
    return [resultado]


def fecha_flexible(valor):
    """mm/dd/yyyy (formato Exiros) y, si no es válida, dd/mm/yyyy; si no es fecha, deja el texto."""
    for formato in ("%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(valor, formato)
        except (TypeError, ValueError):
            pass
    return valor


def leer_filas_excel(texto):
    """Lee filas copiadas del Excel de control (columnas A..AA separadas por tab, con o sin encabezados)."""
    campo_de = {column_index_from_string(letra) - 1: campo for campo, letra in COL.items()}
    por_licitacion = {}
    minimo = column_index_from_string(COL["unidad"])
    for n, linea in enumerate(texto.replace("\r", "").split("\n"), start=1):
        if not linea.strip():
            continue
        celdas = [c.replace("\xa0", " ").strip() for c in linea.split("\t")]
        if len(celdas) < minimo:
            log_debug.debug("  línea %d descartada (Excel): %d columnas, se necesitan al menos %d (A..X) -> %s",
                            n, len(celdas), minimo, corto(linea))
            continue
        if not re.fullmatch(r"\d+", celdas[3]):
            log_debug.debug("  línea %d descartada (Excel): columna D (No. de Licitacion) no es número: %s",
                            n, corto(celdas[3]))
            continue
        log_debug.debug("  línea %d aceptada (Excel): %d columnas, licitación %s, descripción %s",
                        n, len(celdas), celdas[3], corto(celdas[14] if len(celdas) > 14 else ""))
        datos = {campo: celdas[i] or None for i, campo in campo_de.items() if i < len(celdas)}
        extras = {get_column_letter(i + 1): v for i, v in enumerate(celdas[:ULTIMA_COLUMNA])
                  if v and i not in campo_de and get_column_letter(i + 1) not in NO_ESCRIBIR}
        licitacion = numero(datos["licitacion"])
        encabezado = {k: datos[k] for k in ("nombre", "descarga", "solicitud", "fecha_cierre", "hora_cierre",
                                            "comprador")}
        encabezado["licitacion"] = licitacion
        items = por_licitacion.setdefault(licitacion, (encabezado, []))[1]
        items.append({
            "numero": numero(datos["item"]) or len(items) + 1,
            "descripcion_corta": datos["descripcion_corta"],
            "descripcion_larga": quitar_codigo_material(datos["descripcion_larga"]) or None,
            "cliente": datos["cliente"],
            "planta": datos["planta"],
            "cantidad": numero(datos["cantidad"]),
            "unidad": datos["unidad"],
            "compromiso": fecha_flexible(datos["compromiso"]) if datos["compromiso"] else None,
            "marca": datos["marca"],
            "extras": extras,
        })
    return list(por_licitacion.values())


def es_fila_item(fila):
    return bool(fila) and re.fullmatch(r"\d+", fila[0]) is not None and any(FECHA.fullmatch(c) for c in fila)


FECHA = re.compile(r"\d{2}/\d{2}/\d{4}")
NUMERO = re.compile(r"\d+(?:[.,]\d+)?")


def columnas_item(fila):
    """Devuelve (descripción, cliente, cantidad, unidad, fecha) de una fila de ítem."""
    if len(fila) >= 9 and FECHA.fullmatch(fila[8]):
        return fila[2], fila[3], fila[6], fila[7], fila[8]
    resto = [c for c in fila[1:] if c]
    descripcion, cliente = (resto + ["", ""])[:2]
    fecha = next(c for c in resto if FECHA.fullmatch(c))
    otros = resto[2:resto.index(fecha)]
    # la cantidad pedida es el último número antes de la unidad (los anteriores son precio / cantidad cotizada)
    cantidad = next((c for c in reversed(otros) if NUMERO.fullmatch(c)), "")
    unidad = next((c for c in otros if not NUMERO.fullmatch(c)), "")
    return descripcion, cliente, cantidad, unidad, fecha


def analizar(parrafos, filas):
    texto = "\n".join(parrafos)

    cierre = re.search(r"\d+m\s*(\d{2}/\d{2}/\d{4})\s+(\d{1,2}:\d{2}\s*[AP]M)", texto) \
        or re.search(r"^Close\s*\n.*?(\d{2}/\d{2}/\d{4})\s+(\d{1,2}:\d{2}\s*[AP]M)", texto, re.MULTILINE)
    encabezado = {
        "nombre": parrafos[0] if parrafos else None,
        "licitacion": numero(buscar(r"^N\S*\s+(\d+)\s*$", texto)),
        "descarga": date.today().strftime("%m/%d/%Y"),
        "solicitud": buscar(r"Start date:\s*(\S+)", texto),
        "fecha_cierre": cierre.group(1) if cierre else None,
        "hora_cierre": cierre.group(2) if cierre else None,
        "comprador": buscar(r"Buyer:\s*(.+)$", texto),
    }
    log_debug.debug("Encabezado del plano: %s", encabezado)
    for campo in ("licitacion", "solicitud", "fecha_cierre", "comprador"):
        if not encabezado[campo]:
            log_debug.warning("No se encontró '%s' en el plano (se busca: licitacion='N° 123', solicitud='Start "
                              "date:', fecha_cierre='5d 3h 39m09/29/2026 12:00 PM', comprador='Buyer:')", campo)

    items = []
    for i, fila in enumerate(filas):
        if not es_fila_item(fila):
            if fila and re.fullmatch(r"\d+", fila[0]):
                log_debug.debug("  fila %d descartada (plano): empieza con número pero no tiene fecha mm/dd/aaaa -> %s",
                                i, corto(fila, 120))
            continue
        log_debug.debug("  fila %d aceptada como ítem (plano): %s", i, corto(fila, 120))
        detalle = ""
        for f in filas[i + 1:]:
            if es_fila_item(f):
                break
            detalle = next((c for c in f if re.match(r"\d{5,}\s*-\s", c)), "")
            if detalle:
                break
        if not detalle:
            siguiente = next((f for f in filas[i + 1:] if any(f)), [])
            detalle = "" if es_fila_item(siguiente) else next((c for c in siguiente if c), "")
        larga = html.unescape(detalle.split("\n")[0]).strip()
        descripcion, cliente_planta, cantidad, unidad, fecha = columnas_item(fila)
        cliente, _, planta = cliente_planta.partition(",")
        items.append({
            "numero": int(fila[0]),
            "descripcion_corta": descripcion,
            "descripcion_larga": quitar_codigo_material(larga) or None,
            "cliente": cliente.strip(),
            "planta": planta.strip() or None,
            "cantidad": numero(cantidad),
            "unidad": unidad or None,
            "compromiso": fecha_us(fecha) if fecha else None,
            "material": numero(buscar(r"^(\d+)\s*-", larga)),
            "marca": buscar(r"FABRICANTE 1:\s*([^;]+)", larga),
            "referencia": buscar(r"MODELO 1:\s*([^;]+)", larga),
        })
        log_debug.debug("    ítem leído: %s", {k: v for k, v in items[-1].items() if k != "descripcion_larga"})
        if not larga:
            log_debug.warning("    ítem %s sin descripción larga (la fila siguiente no tiene el detalle)", fila[0])
    if not items:
        log_debug.warning("No se encontró ninguna fila de ítem: debe empezar con el número del ítem y tener la "
                          "fecha 'Date needed' en formato mm/dd/aaaa")
    return encabezado, items


def opciones_lista(ws, columna, fila):
    """Devuelve las opciones de la lista desplegable de una celda (si tiene)."""
    celda = f"{columna}{fila}"
    for dv in ws.data_validations.dataValidation:
        if dv.type == "list" and dv.formula1 and celda in dv.sqref:
            return [o.strip() for o in dv.formula1.strip('"').split(",")]
    return []


def ajustar_a_lista(valor, opciones):
    """Usa el valor de la lista desplegable que coincide con el del Word (ignorando mayúsculas)."""
    if not valor:
        return valor
    for op in opciones:
        if op.lower() == valor.lower():
            return op
    return valor


def quitar_codigo_material(texto):
    """Quita el código del material del inicio de la descripción larga ('72117900 - HOJA ABRASIVA; ...')."""
    return re.sub(r"^\s*\d+\s*-\s+", "", texto or "", count=1)


def hoja_existente(wb, licitacion):
    """Devuelve la hoja ya creada para esa licitación (si existe)."""
    for ws in wb.worksheets:
        if ws.title != HOJA and str(licitacion) in (ws.title, str(ws["D2"].value)):
            return ws
    return None


def nombre_hoja(wb, licitacion):
    base = re.sub(r"[\[\]:*?/\\]", " ", str(licitacion)).strip()[:31] or "Sin numero"
    titulo, n = base, 2
    while titulo in wb.sheetnames:
        sufijo = f" ({n})"
        titulo, n = base[:31 - len(sufijo)] + sufijo, n + 1
    return titulo


def copiar_formato(origen, fila_origen, destino, fila_destino):
    """Copia a la fila destino el formato de la fila origen (fuente, bordes, alineación, alto...)."""
    for col in range(1, ULTIMA_COLUMNA + 1):
        destino.cell(fila_destino, col)._style = copy(origen.cell(fila_origen, col)._style)
    destino.row_dimensions[fila_destino].height = origen.row_dimensions[fila_origen].height


def crear_hoja(wb, base, titulo):
    """Crea una hoja nueva con los encabezados, anchos, vista y listas desplegables de la hoja base."""
    ws = wb.create_sheet(titulo)
    copiar_formato(base, 1, ws, 1)
    for col in range(1, ULTIMA_COLUMNA + 1):
        ws.cell(1, col).value = base.cell(1, col).value
    for letra, dim in base.column_dimensions.items():
        ws.column_dimensions[letra].width = dim.width
        ws.column_dimensions[letra].min, ws.column_dimensions[letra].max = dim.min, dim.max
        ws.column_dimensions[letra].hidden = dim.hidden
    ws.freeze_panes = base.freeze_panes
    ws.sheet_view.zoomScale = base.sheet_view.zoomScale
    ws.auto_filter.ref = base.auto_filter.ref
    for dv in base.data_validations.dataValidation:
        ws.add_data_validation(deepcopy(dv))
    return ws


def titulo_columna(ws, columna):
    return str(ws[f"{columna}1"].value or columna).replace("\xa0", " ").strip()


def valor_json(valor):
    return valor.strftime("%m/%d/%Y") if isinstance(valor, datetime) else valor


def buscar_excel():
    candidatos = [p for p in CARPETA.glob("*.xlsx")
                  if not p.name.startswith("~$") and HOJA in openpyxl.load_workbook(p, read_only=True).sheetnames]
    if len(candidatos) == 0:
        # No hay Excel, copiar plantilla desde templates
        plantilla = CARPETA / "templates" / "Plantilla EXIROS.xlsx"
        if plantilla.exists():
            destino = CARPETA / "EXIROS.xlsx"
            shutil.copy(plantilla, destino)
            log_debug.info(f"No se encontró Excel. Copiada plantilla desde templates: {destino.name}")
            return destino
        else:
            raise ValueError(f"No hay Excel con la hoja '{HOJA}' y no se encuentra plantilla en templates/Plantilla EXIROS.xlsx")
    elif len(candidatos) > 1:
        nombres = ", ".join(p.name for p in candidatos)
        raise ValueError(f"Debe haber un solo Excel con la hoja '{HOJA}' en la carpeta (encontrados: {nombres}).")
    return candidatos[0]


def crear_word_solicitud(encabezado, reporte, log, imagenes=(), palabras_recibidas=None):
    """Genera solicitudes/<No. licitación>.docx con el formato de la plantilla (si no existe ya).
    Si ya existe y hay imágenes, se las agrega debajo de lo que ya tenga."""
    palabras_recibidas = set() if palabras_recibidas is None else palabras_recibidas
    destino = SOLICITUDES / f"{encabezado['licitacion']}.docx"
    reporte.setdefault("words_procesados", []).append(destino.name)
    palabras_recibidas.add(str(destino))
    try:
        if destino.exists():
            if not imagenes:
                log(f"  - Word '{destino.name}' ya existe, no se vuelve a generar ni actualizar")
                return
            nuevas = agregar_imagenes_word(destino, imagenes)
            if nuevas:
                reporte["imagenes"] += nuevas
                log(f"  {nuevas} imagen(es) agregada(s) al Word existente: solicitudes\\{destino.name}")
            else:
                log(f"  - Word '{destino.name}' ya existe y ya tiene esas imágenes, no se cambia")
                return
        elif not PLANTILLA_SOLICITUD.exists():
            log(f"  - No se generó el Word: falta la plantilla '{PLANTILLA_SOLICITUD}'")
            return
        else:
            generar_word_solicitud(encabezado, destino, imagenes=imagenes)
            reporte["imagenes"] += len(imagenes)
            log(f"  Word generado: solicitudes\\{destino.name}"
                + (f" (con {len(imagenes)} imagen(es))" if imagenes else ""))
    except PermissionError:
        log(f"  - No se pudo guardar '{destino.name}': ciérrelo en Word")
        return
    reporte["words_generados"].append(destino.name)


def quitar_words_anteriores(mantenidos, log):
    """Deja en solicitudes\\ solo los Word generados en esta ejecución (borra los de ejecuciones anteriores)."""
    if not SOLICITUDES.is_dir():
        return []
    eliminados = []
    for viejo in sorted(SOLICITUDES.glob("*.docx")):
        if str(viejo) in mantenidos:
            continue
        try:
            viejo.unlink()
            eliminados.append(viejo.name)
            log(f"  Word de una ejecución anterior eliminado (solo queda el último generado): solicitudes\\{viejo.name}")
            log_debug.info("Word anterior eliminado: %s", viejo)
        except OSError as e:
            log(f"  No se pudo eliminar 'solicitudes\\{viejo.name}': {e}")
    return eliminados


def procesar(words, excel, log=print, imagenes=()):
    """Crea una hoja por cada licitación de los Word indicados. Devuelve (reporte, ruta del reporte JSON).
    imagenes: rutas de imágenes que se ponen en el Word de cada licitación procesada."""
    words = [w if isinstance(w, TextoPegado) else Path(w) for w in words]
    excel = Path(excel)
    log_debug.debug("procesar: %d fuente(s) %s -> Excel '%s'", len(words), [w.name for w in words], excel)
    wb = openpyxl.load_workbook(excel)
    base = wb[HOJA]
    log_debug.debug("Excel abierto. Hojas actuales: %s", wb.sheetnames)

    ahora = datetime.now()
    reporte = {
        "fecha_ejecucion": ahora.strftime("%m/%d/%Y %I:%M:%S %p"),
        "excel": excel.name,
        "archivos_word": [p.name for p in words],
        "estado": "sin cambios",
        "respaldo": None,
        "hojas_creadas": [],
        "words_generados": [],
        "words_procesados": [],
        "words_eliminados": [],
        "imagenes": 0,
        "total_agregados": 0,
        "total_omitidos": 0,
        "agregados": [],
        "omitidos": [],
    }
    palabras_recibidas = set()
    leer_procesos_cache = []

    for ruta, (encabezado, items) in ((r, p) for r in words for p in leer_procesos(r)):
        leer_procesos_cache.append((encabezado, items))
        log(f"\n{ruta.name}: licitación {encabezado['licitacion']} - {len(items)} ítem(s)")
        encabezado["correo_comprador"] = correo_de(encabezado.get("comprador"), encabezado.get("correo_comprador"))
        if items and encabezado["licitacion"]:
            crear_word_solicitud(encabezado, reporte, log, list(imagenes), palabras_recibidas)
        existente = hoja_existente(wb, encabezado["licitacion"])
        log_debug.debug("Licitación %s: hoja existente=%s, ítems=%d", encabezado["licitacion"],
                        existente.title if existente else None, len(items))
        if existente or not items:
            motivo = f"Ya existe la hoja '{existente.title}'" if existente else "El plano no tiene ítems"
            log(f"  - Se omite: {motivo}")
            reporte["omitidos"].extend({
                "archivo_word": ruta.name, "licitacion": encabezado["licitacion"], "item": item["numero"],
                "descripcion": item["descripcion_corta"], "motivo": motivo,
            } for item in items)
            continue
        ws = crear_hoja(wb, base, nombre_hoja(wb, encabezado["licitacion"]))
        for hoja in wb.worksheets:
            hoja.sheet_view.tabSelected = False
        wb.active = ws
        ws.sheet_view.tabSelected = True
        reporte["hojas_creadas"].append(ws.title)
        log(f"  Hoja nueva: '{ws.title}'")
        for fila, item in enumerate(items, start=2):
            copiar_formato(base, FILA_MODELO, ws, fila)
            datos = {**encabezado, **item, "item": fila - 1}
            datos["cliente"] = ajustar_a_lista(datos["cliente"], opciones_lista(ws, COL["cliente"], fila))
            datos["planta"] = ajustar_a_lista(datos["planta"], opciones_lista(ws, COL["planta"], fila))
            for campo, columna in COL.items():
                if datos.get(campo) not in (None, ""):
                    ws[f"{columna}{fila}"] = datos[campo]
            for columna, valor in item.get("extras", {}).items():
                if columna not in NO_ESCRIBIR:
                    ws[f"{columna}{fila}"] = valor
            log_debug.debug("  hoja '%s' fila %d escrita: %s", ws.title, fila,
                            {get_column_letter(c): corto(ws.cell(fila, c).value, 40)
                             for c in range(1, ULTIMA_COLUMNA + 1) if ws.cell(fila, c).value not in (None, "")})
            log(f"  + Fila {fila}: {item['descripcion_corta']}")
            columnas = [get_column_letter(i) for i in range(1, ULTIMA_COLUMNA + 1)]
            reporte["agregados"].append({
                "archivo_word": ruta.name, "hoja": ws.title, "fila": fila, "item_word": item["numero"],
                "datos": {titulo_columna(ws, c): valor_json(ws[f"{c}{fila}"].value)
                          for c in columnas if ws[f"{c}{fila}"].value not in (None, "")},
            })

    reporte["total_agregados"] = len(reporte["agregados"])
    reporte["total_omitidos"] = len(reporte["omitidos"])
    if any(items for _, items in leer_procesos_cache):
        reporte["words_eliminados"] = quitar_words_anteriores(palabras_recibidas, log)

    if reporte["agregados"]:
        RESPALDOS.mkdir(parents=True, exist_ok=True)
        respaldo = RESPALDOS / f"{excel.stem} - respaldo {ahora:%Y%m%d-%H%M%S}{excel.suffix}"
        shutil.copy2(excel, respaldo)
        try:
            log_debug.debug("Guardando Excel '%s' (respaldo '%s')", excel, respaldo)
            wb.save(excel)
            log_debug.debug("Excel guardado. Hojas: %s", wb.sheetnames)
            reporte.update(estado="guardado", respaldo=respaldo.name)
            log(f"\n{reporte['total_agregados']} fila(s) agregada(s) en {len(reporte['hojas_creadas'])} hoja(s) "
                f"nueva(s) de '{excel.name}'. Respaldo: '{respaldo.name}'")
        except PermissionError:
            log_debug.error("PermissionError al guardar '%s': el archivo está abierto en Excel", excel)
            respaldo.unlink()
            reporte["estado"] = "error: el Excel estaba abierto, no se guardó nada"
            log(f"\nNo se pudo guardar: cierre '{excel.name}' en Excel y vuelva a ejecutar.")
    else:
        log("\nNo hay filas nuevas para agregar.")

    REPORTES.mkdir(parents=True, exist_ok=True)
    archivo_reporte = REPORTES / f"reporte {ahora:%Y%m%d-%H%M%S}.json"
    archivo_reporte.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"Reporte: reportes\\{archivo_reporte.name}")
    return reporte, archivo_reporte


def buscar_excel():
    """Devuelve el Excel de trabajo estándar. Si no existe, lo crea desde templates/Plantilla EXIROS.xlsx."""
    plantilla = CARPETA / "templates" / "Plantilla EXIROS.xlsx"
    destino = CARPETA / "Copia de EXIROS (control).xlsx"
    
    # Si ya existe el Excel de trabajo, usarlo
    if destino.exists():
        try:
            wb_test = openpyxl.load_workbook(destino, read_only=True)
            if HOJA in wb_test.sheetnames:
                wb_test.close()
                log_debug.debug("Excel de trabajo encontrado: '%s'", destino.name)
                return destino
            wb_test.close()
        except Exception as e:
            log_debug.warning("Error al abrir '%s': %s", destino, e)
    
    # Si no existe o no tiene la hoja correcta, copiar desde plantilla
    if not plantilla.exists():
        raise ValueError(f"No se encontró la plantilla estándar: {plantilla}")
    
    try:
        shutil.copy2(plantilla, destino)
        log_debug.info("Excel de trabajo creado desde plantilla: '%s'", destino.name)
        return destino
    except (OSError, PermissionError) as e:
        raise ValueError(f"No se pudo crear el Excel de trabajo: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*", help="Archivos .docx (por defecto todos los de la carpeta)")
    ap.add_argument("--excel", help="Excel de destino")
    ap.add_argument("--debug", action="store_true", help="Muestra y guarda en logs/debug.log cada paso")
    args = ap.parse_args()

    words = [Path(w) for w in args.words] or sorted(
        p for p in CARPETA.glob("*.docx") if not p.name.startswith("~$"))
    if not words:
        sys.exit("No se encontraron archivos .docx.")
    if args.debug:
        configurar_debug()
    try:
        procesar(words, args.excel or buscar_excel())
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
