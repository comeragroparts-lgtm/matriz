"""Lee los planos de SUPLOS (Word) y llena el "Formato comercial procesos de licitación" por cada proceso.

Uso:
    python leer_suplos.py                    -> procesa todos los planos .docx de la carpeta SUPLOS
    python leer_suplos.py plano1.docx ...    -> procesa solo los planos indicados

Por cada proceso se genera SUPLOS/formatos/Formato comercial - <No. proceso>.docx
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import docx

from leer_planos import TextoPegado, configurar_debug, corto, log_debug

if getattr(sys, "frozen", False):
    # Si está empaquetado como exe: sys.executable está en dist/Lector de planos/_internal/Lector de planos.exe
    CARPETA_BASE = Path(sys.executable).resolve().parent
    # Subir hasta encontrar "Lector de planos"
    while CARPETA_BASE.name.lower() != "lector de planos" and CARPETA_BASE.parent != CARPETA_BASE:
        CARPETA_BASE = CARPETA_BASE.parent
    # templates/ está en _internal/
    if (CARPETA_BASE / "_internal" / "templates").exists():
        CARPETA_BASE = CARPETA_BASE / "_internal"
else:
    # Si se ejecuta como script desde apps/app_suplos/
    CARPETA_BASE = Path(__file__).resolve().parent
    # Verificar si estamos en apps/app_suplos/, subir a raíz
    if CARPETA_BASE.name == "app_suplos" and CARPETA_BASE.parent.name == "apps":
        CARPETA_BASE = CARPETA_BASE.parent.parent

CARPETA = CARPETA_BASE / "apps" / "app_suplos"
FORMATOS = CARPETA / "formatos"
REPORTES = CARPETA / "reportes"
NOMBRE_PLANTILLA = "Formato comercial"
# Ruta de firma: buscar en assets
NOMBRE_FIRMA = CARPETA_BASE / "assets" / "images" / "FIRMA RONALD.png"

# Nombre corto del cliente en el plano -> razón social que va en el formato
ALIAS_CLIENTES = {
    "acuacar": "Aguas de Cartagena",
}

# Etiqueta (inicio del texto de la columna izquierda del formato) -> campo del plano
CAMPOS_FORMATO = {
    "Cliente/ Razón social": "cliente",
    "Número del proceso": "proceso",
    "Nombre del proceso": "nombre",
    "Fecha y hora límite de entrega": "fecha_limite",
    "Fecha límite para preguntas": "fecha_preguntas",
    "Nombre comprador": "comprador",
}


def limpiar(texto):
    return re.sub(r"\s+", " ", texto.replace("\xa0", " ")).strip()


def celdas_unicas(fila):
    """Celdas de la fila sin repetir las combinadas."""
    vistas, celdas = set(), []
    for c in fila.cells:
        if id(c._tc) not in vistas:
            vistas.add(id(c._tc))
            celdas.append(limpiar(c.text))
    return celdas


def leer_plano(ruta):
    """Devuelve la lista de procesos del plano (una fila de tabla por proceso)."""
    return procesos_desde_filas([celdas_unicas(f) for tabla in docx.Document(ruta).tables for f in tabla.rows])


def leer_texto(texto):
    """Lee el plano pegado como texto: una fila por proceso con columnas separadas por tab,
    o los 6 datos uno por línea (proceso, nombre, cliente, comprador, fecha publicación, fecha límite)."""
    lineas = [limpiar(l) for l in texto.replace("\r", "").split("\n")]
    filas = [[limpiar(c) for c in l.split("\t")] for l in texto.replace("\r", "").split("\n") if l.strip()]
    log_debug.debug("Texto SUPLOS: %d caracteres, %d líneas no vacías. Primeras: %s", len(texto), len(filas),
                    [corto(l, 60) for l in texto.split("\n")[:3]])
    log_debug.debug("Intento 1: una fila por proceso (columnas separadas por tab)")
    procesos = procesos_desde_filas(filas)
    if not procesos:
        lineas = [l for l in lineas if l]
        log_debug.debug("Intento 2: 6 datos uno por línea (%d líneas -> %d grupo(s))", len(lineas),
                        -(-len(lineas) // 6))
        procesos = procesos_desde_filas([lineas[i:i + 6] for i in range(0, len(lineas), 6)])
    return procesos


def leer_fuente(fuente):
    procesos = leer_texto(fuente.texto) if isinstance(fuente, TextoPegado) else leer_plano(fuente)
    log_debug.debug("'%s': %d proceso(s) %s", fuente.name, len(procesos), [p["proceso"] for p in procesos])
    return procesos


def procesos_desde_filas(filas):
    procesos = []
    for n, c in enumerate(filas, start=1):
        c = [x for x in c if x] if len(c) > 6 else c
        if len(c) < 6:
            log_debug.debug("  fila %d descartada: %d dato(s), se necesitan 6 -> %s", n, len(c), corto(c, 120))
            continue
        if not c[0] or not re.search(r"\d", c[5]):
            log_debug.debug("  fila %d descartada: sin número de proceso o la 6ª columna (fecha límite) no tiene "
                            "números -> %s", n, corto(c, 120))
            continue
        log_debug.debug("  fila %d aceptada: %s", n, corto(c, 120))
        procesos.append({
            "proceso": c[0],
            "nombre": c[1],
            "cliente_plano": c[2],
            "cliente": ALIAS_CLIENTES.get(c[2].lower(), c[2]),
            "comprador": c[3],
            "fecha_publicacion": c[4],
            "fecha_limite": c[5],
            "fecha_preguntas": c[5],
        })
    return procesos


def escribir_celda(celda, texto):
    """Reemplaza el texto de la celda conservando el formato del primer run."""
    parrafo = celda.paragraphs[0]
    for p in celda.paragraphs[1:]:
        p._element.getparent().remove(p._element)
    runs = parrafo.runs
    if runs:
        runs[0].text = texto
        for r in runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        parrafo.add_run(texto)


def llenar_formato(plantilla, proceso, destino):
    doc = docx.Document(plantilla)
    llenados = {}
    for tabla in doc.tables:
        for fila in tabla.rows:
            celdas = list(dict.fromkeys(fila.cells))
            if len(celdas) < 2:
                continue
            etiqueta = limpiar(celdas[0].text)
            for inicio, campo in CAMPOS_FORMATO.items():
                if etiqueta.lower().startswith(inicio.lower()) and proceso.get(campo):
                    escribir_celda(celdas[1], proceso[campo])
                    llenados[etiqueta] = proceso[campo]
    firma = buscar_firma()
    if firma:
        ultimo = doc.paragraphs[-1] if doc.paragraphs else None
        parrafo = ultimo if ultimo is not None and not ultimo.text.strip() and not ultimo._p.xpath(".//w:drawing") \
            else doc.add_paragraph()
        parrafo.add_run().add_picture(str(firma))
        log_debug.debug("Firma '%s' agregada al final de '%s'", firma.name, Path(destino).name)
    else:
        log_debug.warning("No se encontró la imagen de firma '%s' (ni en SUPLOS ni en la carpeta principal)",
                          NOMBRE_FIRMA)
    doc.save(destino)
    return llenados


def buscar_firma():
    """Busca la firma en multimedia/ o en la raíz."""
    candidatos = [
        NOMBRE_FIRMA,
        CARPETA_BASE / "FIRMA RONALD.png",
        CARPETA_BASE.parent / "multimedia" / "FIRMA RONALD.png",
    ]
    return next((p for p in candidatos if p.exists()), None)


def buscar_plantilla():
    """Busca la plantilla en templates/ (empaquetado) o en CARPETA (desarrollo)."""
    # Prioridad 1: templates/ (empaquetado y desarrollo)
    plantilla_templates = CARPETA_BASE / "templates" / "Plantilla SUPLOS.docx"
    if plantilla_templates.exists():
        return plantilla_templates
    
    # Prioridad 2: CARPETA (apps/app_suplos/)
    plantillas = [p for p in CARPETA.glob("*.docx")
                  if p.name.startswith(NOMBRE_PLANTILLA) and not p.name.startswith("~$")]
    if len(plantillas) == 1:
        return plantillas[0]
    if len(plantillas) > 1:
        encontradas = ", ".join(p.name for p in plantillas)
        raise ValueError(
            f"Debe haber una sola plantilla '{NOMBRE_PLANTILLA}...docx' en {CARPETA}.\n"
            f"Encontradas: {encontradas}"
        )
    
    # No encontrada
    raise ValueError(
        f"No se encontró la plantilla SUPLOS.\n"
        f"Buscado en:\n"
        f"  - {plantilla_templates}\n"
        f"  - {CARPETA / (NOMBRE_PLANTILLA + '*.docx')}"
    )


def buscar_planos():
    return sorted(p for p in CARPETA.glob("*.docx")
                  if not p.name.startswith(("~$", NOMBRE_PLANTILLA)))


def nombre_archivo(proceso):
    seguro = re.sub(r'[<>:"/\\|?*]', "-", proceso)
    return f"{NOMBRE_PLANTILLA} - {seguro}.docx"


def procesar(planos, plantilla=None, log=print):
    """Genera un formato por cada proceso de los planos. Devuelve (reporte, ruta del reporte JSON)."""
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
                reporte["omitidos"].append({"plano": ruta.name, "proceso": proceso["proceso"],
                                            "motivo": f"Ya existe '{destino.name}'"})
                continue
            try:
                log_debug.debug("Llenando '%s' con plantilla '%s': %s", destino.name, plantilla.name, proceso)
                llenados = llenar_formato(plantilla, proceso, destino)
                log_debug.debug("Campos llenados en '%s': %s", destino.name, llenados)
                faltan = set(CAMPOS_FORMATO) - {k for k in CAMPOS_FORMATO for e in llenados
                                                if e.lower().startswith(k.lower())}
                if faltan:
                    log_debug.warning("No se encontró en la plantilla la fila para: %s", sorted(faltan))
            except PermissionError:
                log_debug.error("PermissionError al guardar '%s' (abierto en Word)", destino)
                log(f"  - {proceso['proceso']}: no se pudo guardar, cierre '{destino.name}' en Word")
                reporte["omitidos"].append({"plano": ruta.name, "proceso": proceso["proceso"],
                                            "motivo": "Archivo abierto en Word"})
                continue
            log(f"  + {proceso['proceso']}: formatos\\{destino.name}")
            reporte["generados"].append({"plano": ruta.name, "proceso": proceso["proceso"],
                                         "archivo": destino.name, "datos": llenados})
    reporte["total_generados"] = len(reporte["generados"])
    reporte["total_omitidos"] = len(reporte["omitidos"])

    REPORTES.mkdir(parents=True, exist_ok=True)
    archivo_reporte, n = REPORTES / f"reporte {ahora:%Y%m%d-%H%M%S}.json", 2
    while archivo_reporte.exists():
        archivo_reporte, n = REPORTES / f"reporte {ahora:%Y%m%d-%H%M%S} ({n}).json", n + 1
    archivo_reporte.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"\n{reporte['total_generados']} formato(s) generado(s). Reporte: SUPLOS\\reportes\\{archivo_reporte.name}")
    return reporte, archivo_reporte


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("planos", nargs="*", help="Planos .docx (por defecto todos los de la carpeta SUPLOS)")
    ap.add_argument("--debug", action="store_true", help="Muestra y guarda en logs/debug_suplos.log cada paso")
    args = ap.parse_args()
    if args.debug:
        configurar_debug("debug_suplos")
    planos = [Path(p) for p in args.planos] or buscar_planos()
    if not planos:
        sys.exit(f"No se encontraron planos .docx en {CARPETA}.")
    try:
        procesar(planos)
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
