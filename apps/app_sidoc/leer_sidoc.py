"""Lee los planos/correos de SIDOC (Word o texto pegado) y llena el "Formato comercial procesos de licitación".

Uso:
    python leer_sidoc.py                    -> procesa todos los planos .docx de la carpeta SIDOC
    python leer_sidoc.py plano1.docx ...    -> procesa solo los planos indicados

Por cada proceso se genera SIDOC/formatos/Formato comercial - <No. proceso>.docx
"""
import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import docx

from leer_planos import TextoPegado, configurar_debug, corto, log_debug
from leer_suplos import CAMPOS_FORMATO, llenar_formato, limpiar, nombre_archivo

# Plantilla específica de SIDOC
NOMBRE_PLANTILLA = "Plantilla SIDOC"

if getattr(sys, "frozen", False):
    # Si está empaquetado como exe: sys.executable está en dist/Lector de planos/_internal/Lector de planos.exe
    BASE_DIR = Path(sys.executable).resolve().parent
    # Subir hasta encontrar "Lector de planos"
    while BASE_DIR.name.lower() != "lector de planos" and BASE_DIR.parent != BASE_DIR:
        BASE_DIR = BASE_DIR.parent
    # templates/ está en _internal/
    if (BASE_DIR / "_internal" / "templates").exists():
        BASE_DIR = BASE_DIR / "_internal"
else:
    # Si se ejecuta como script desde apps/app_sidoc/
    BASE_DIR = Path(__file__).resolve().parent
    # Verificar si estamos en apps/app_sidoc/, subir a raíz
    if BASE_DIR.name == "app_sidoc" and BASE_DIR.parent.name == "apps":
        BASE_DIR = BASE_DIR.parent.parent
    if BASE_DIR.name == "app_sidoc" and BASE_DIR.parent.name == "apps":
        BASE_DIR = BASE_DIR.parent.parent

CARPETA = BASE_DIR / "apps" / "app_sidoc"
FORMATOS = CARPETA / "formatos"
REPORTES = CARPETA / "reportes"

HORA_POR_DEFECTO = "10:00:00 am"


def asegurar_carpeta_sidoc():
    """Crea la estructura de carpetas de SIDOC. La plantilla se busca en templates/ (compartida con SUPLOS)."""
    CARPETA.mkdir(parents=True, exist_ok=True)
    FORMATOS.mkdir(parents=True, exist_ok=True)
    REPORTES.mkdir(parents=True, exist_ok=True)
    # La plantilla ahora se busca en templates/ mediante buscar_plantilla() de leer_suplos


def formatear_fecha_hora(fecha_texto: str) -> str:
    """Agrega '10:00:00 am' a la fecha límite si no incluye hora."""
    fecha_limpia = limpiar(fecha_texto)
    if not fecha_limpia:
        return ""
    if re.search(r"\d{1,2}:\d{2}", fecha_limpia):
        return fecha_limpia
    return f"{fecha_limpia} / {HORA_POR_DEFECTO}"


def extraer_procesos_correo(texto: str):
    """Extrae uno o varios procesos desde el texto del correo de solicitud de cotización de SIDOC (Abastyc)."""
    bloques = re.split(r"(?=Solicitud de cotizaci[oó]n\s+SC-\d+)", texto, flags=re.IGNORECASE)
    procesos = []

    for bloque in bloques:
        bloque_limpio = bloque.strip()
        if not bloque_limpio:
            continue

        lineas = [limpiar(l) for l in bloque_limpio.replace("\r", "").split("\n") if limpiar(l)]
        if not lineas:
            continue

        # 1. Número de proceso (ej. SC-00071022)
        proceso = None
        m_sol = re.search(r"(?:Solicitud\s*\n\s*|Solicitud de cotizaci[oó]n\s+)(SC-\d+|[A-Z]{2,}-\d+)", bloque_limpio, re.IGNORECASE)
        if m_sol:
            proceso = limpiar(m_sol.group(1))
        else:
            for i, l in enumerate(lineas):
                if l.lower() in ("solicitud", "número del proceso", "numero del proceso", "no. proceso") and i + 1 < len(lineas):
                    if re.search(r"\d", lineas[i + 1]):
                        proceso = lineas[i + 1]
                        break
            if not proceso:
                m_sc = re.search(r"\b(SC-\d+)\b", bloque_limpio, re.IGNORECASE)
                if m_sc:
                    proceso = m_sc.group(1).upper()

        # 2. Fecha límite (ej. 23/11/2026)
        fecha_raw = None
        for i, l in enumerate(lineas):
            if re.fullmatch(r"fecha\s+l[ií]mite:?", l, re.IGNORECASE) and i + 1 < len(lineas):
                fecha_raw = lineas[i + 1]
                break
            m_fl = re.match(r"fecha\s+l[ií]mite\s*[:\-]\s*(.+)$", l, re.IGNORECASE)
            if m_fl:
                fecha_raw = m_fl.group(1)
                break
        if not fecha_raw:
            m_fecha = re.search(r"\b(\d{1,2}/\d{1,2}/\d{4})\b", bloque_limpio)
            if m_fecha:
                fecha_raw = m_fecha.group(1)

        if not proceso or not fecha_raw:
            continue

        # 3. Nombre del proceso
        nombre = None
        for l in lineas:
            if re.match(r"Solicitud de cotizaci[oó]n\b", l, re.IGNORECASE):
                nombre = l
                break
        if not nombre:
            nombre = f"Solicitud de cotización {proceso} — SIDOC"

        # 4. Cliente
        cliente = "SIDOC"
        m_cli = re.search(r"solicitud de cotizaci[oó]n de\s+([A-Za-zÁÉÍÓÚÑáéíóúñ0-9 ._-]+?)\s+por\s+\d+\s+[ií]tem", bloque_limpio, re.IGNORECASE)
        if m_cli:
            cliente = limpiar(m_cli.group(1))

        # 5. Comprador / remitente
        comprador = "Abastyc · SIDOC"
        for l in lineas:
            m_rem = re.match(r"^([^<]+)<[^>@]+@[^>]+>$", l)
            if m_rem:
                comprador = limpiar(m_rem.group(1))
                break
            if "abastyc" in l.lower() and "mensaje automático" not in l.lower() and "<" not in l:
                comprador = l
                break

        fecha_final = formatear_fecha_hora(fecha_raw)
        datos_proc = {
            "proceso": proceso,
            "nombre": nombre,
            "cliente_plano": cliente,
            "cliente": cliente,
            "comprador": comprador,
            "fecha_publicacion": "",
            "fecha_limite": fecha_final,
            "fecha_preguntas": fecha_final,
        }
        log_debug.debug("Proceso SIDOC extraído de correo: %s", datos_proc)
        procesos.append(datos_proc)

    return procesos


def procesos_desde_filas(filas):
    """Soporta también tablas o filas de 6 datos como en SUPLOS, asegurando las 10:00:00 am si falta hora."""
    procesos = []
    for n, c in enumerate(filas, start=1):
        c = [x for x in c if x] if len(c) > 6 else c
        if len(c) < 6:
            continue
        if not c[0] or not re.search(r"\d", c[5]):
            continue
        fecha_final = formatear_fecha_hora(c[5])
        procesos.append({
            "proceso": c[0],
            "nombre": c[1],
            "cliente_plano": c[2],
            "cliente": c[2] or "SIDOC",
            "comprador": c[3] or "Abastyc · SIDOC",
            "fecha_publicacion": c[4],
            "fecha_limite": fecha_final,
            "fecha_preguntas": fecha_final,
        })
    return procesos


def leer_texto(texto: str):
    """Lee el plano pegado como correo de SIDOC, o como fila separada por tab / 6 líneas."""
    log_debug.debug("Texto SIDOC: %d caracteres. Primeras líneas: %s", len(texto),
                    [corto(l, 60) for l in texto.split("\n")[:4]])
    procesos = extraer_procesos_correo(texto)
    if procesos:
        return procesos

    lineas = [limpiar(l) for l in texto.replace("\r", "").split("\n") if limpiar(l)]
    filas = [[limpiar(c) for c in l.split("\t")] for l in texto.replace("\r", "").split("\n") if l.strip()]
    procesos = procesos_desde_filas(filas)
    if not procesos and len(lineas) >= 6:
        procesos = procesos_desde_filas([lineas[i:i + 6] for i in range(0, len(lineas), 6)])
    return procesos


def celdas_unicas(fila):
    vistas, celdas = set(), []
    for c in fila.cells:
        if id(c._tc) not in vistas:
            vistas.add(id(c._tc))
            celdas.append(limpiar(c.text))
    return celdas


def leer_plano(ruta):
    """Lee un archivo Word (.docx) que contenga el correo de SIDOC o una tabla de procesos."""
    doc = docx.Document(ruta)
    parrafos = [p.text for p in doc.paragraphs if p.text.strip()]
    filas_tabla = [celdas_unicas(f) for tabla in doc.tables for f in tabla.rows]
    texto_completo = "\n".join(parrafos + ["\t".join(f) for f in filas_tabla])

    procesos = extraer_procesos_correo(texto_completo)
    if not procesos:
        procesos = procesos_desde_filas(filas_tabla)
    return procesos


def leer_fuente(fuente):
    procesos = leer_texto(fuente.texto) if isinstance(fuente, TextoPegado) else leer_plano(fuente)
    log_debug.debug("'%s': %d proceso(s) %s", fuente.name, len(procesos), [p["proceso"] for p in procesos])
    return procesos


def buscar_plantilla():
    """Busca la plantilla en templates/ primero, luego en CARPETA."""
    asegurar_carpeta_sidoc()
    
    # 1. Buscar en templates/ (centralizado para ejecutable)
    carpeta_templates = BASE_DIR / "templates"
    if carpeta_templates.exists():
        plantillas = [
            p for p in carpeta_templates.glob("*.docx")
            if p.name.startswith(NOMBRE_PLANTILLA) and not p.name.startswith("~$")
        ]
        if plantillas:
            return plantillas[0]
    
    # 2. Buscar en CARPETA (carpeta app_sidoc/)
    plantillas = [
        p for p in CARPETA.glob("*.docx")
        if p.name.startswith(NOMBRE_PLANTILLA) and not p.name.startswith("~$")
    ]
    if len(plantillas) == 1:
        return plantillas[0]
    
    raise ValueError(
        f"No se encontró la plantilla '{NOMBRE_PLANTILLA}...docx' en:\n"
        f"  - {carpeta_templates}\n"
        f"  - {CARPETA}"
    )


def buscar_planos():
    asegurar_carpeta_sidoc()
    return sorted(
        p for p in CARPETA.glob("*.docx")
        if not p.name.startswith(("~$", NOMBRE_PLANTILLA))
    )


def procesar(planos, plantilla=None, log=print):
    """Genera un formato comercial por cada proceso de SIDOC. Devuelve (reporte, ruta del reporte JSON)."""
    asegurar_carpeta_sidoc()
    plantilla = Path(plantilla) if plantilla else buscar_plantilla()
    planos = [p if isinstance(p, TextoPegado) else Path(p) for p in planos]
    ahora = datetime.now()
    reporte = {
        "fecha_ejecucion": ahora.strftime("%m/%d/%Y %I:%M:%S %p"),
        "plantilla": plantilla.name,
        "planos": [p.name for p in planos],
        "total_generados": 0,
        "total_omitidos": 0,
        "generados": [],
        "omitidos": [],
    }
    FORMATOS.mkdir(parents=True, exist_ok=True)
    for ruta in planos:
        procesos = leer_fuente(ruta)
        log(f"\n{ruta.name}: {len(procesos)} proceso(s)")
        for proceso in procesos:
            destino = FORMATOS / nombre_archivo(proceso["proceso"])
            if destino.exists():
                log(f"  - {proceso['proceso']}: ya existe '{destino.name}', se omite")
                reporte["omitidos"].append({
                    "plano": ruta.name,
                    "proceso": proceso["proceso"],
                    "motivo": f"Ya existe '{destino.name}'",
                })
                continue
            try:
                log_debug.debug("Llenando '%s' con plantilla '%s': %s", destino.name, plantilla.name, proceso)
                llenados = llenar_formato(plantilla, proceso, destino)
                log_debug.debug("Campos llenados en '%s': %s", destino.name, llenados)
                faltan = set(CAMPOS_FORMATO) - {
                    k for k in CAMPOS_FORMATO for e in llenados if e.lower().startswith(k.lower())
                }
                if faltan:
                    log_debug.warning("No se encontró en la plantilla la fila para: %s", sorted(faltan))
            except PermissionError:
                log_debug.error("PermissionError al guardar '%s' (abierto en Word)", destino)
                log(f"  - {proceso['proceso']}: no se pudo guardar, cierre '{destino.name}' en Word")
                reporte["omitidos"].append({
                    "plano": ruta.name,
                    "proceso": proceso["proceso"],
                    "motivo": "Archivo abierto en Word",
                })
                continue
            log(f"  + {proceso['proceso']}: formatos\\{destino.name}")
            reporte["generados"].append({
                "plano": ruta.name,
                "proceso": proceso["proceso"],
                "archivo": destino.name,
                "datos": llenados,
            })

    reporte["total_generados"] = len(reporte["generados"])
    reporte["total_omitidos"] = len(reporte["omitidos"])

    REPORTES.mkdir(parents=True, exist_ok=True)
    archivo_reporte, n = REPORTES / f"reporte {ahora:%Y%m%d-%H%M%S}.json", 2
    while archivo_reporte.exists():
        archivo_reporte, n = REPORTES / f"reporte {ahora:%Y%m%d-%H%M%S} ({n}).json", n + 1
    archivo_reporte.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"\n{reporte['total_generados']} formato(s) generado(s). Reporte: SIDOC\\reportes\\{archivo_reporte.name}")
    return reporte, archivo_reporte


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("planos", nargs="*", help="Planos .docx (por defecto todos los de la carpeta SIDOC)")
    ap.add_argument("--debug", action="store_true", help="Muestra y guarda en logs/debug_sidoc.log cada paso")
    args = ap.parse_args()
    if args.debug:
        configurar_debug("debug_sidoc")
    planos = [Path(p) for p in args.planos] or buscar_planos()
    if not planos:
        sys.exit(f"No se encontraron planos .docx en {CARPETA}.")
    try:
        procesar(planos)
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
