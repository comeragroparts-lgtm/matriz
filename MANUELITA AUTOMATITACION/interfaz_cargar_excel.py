"""
Interfaz simple: cargar Excel -> ejecutar extractor -> obtener Excel lleno.
Usa extractor_multiitem.py (hereda de extractor_deepseek_api.py sin modificarlo).
- Procesos con VARIOS items: el item 1 va en la fila del proceso y los demás se agregan como
  filas nuevas, bajo el mismo N° PROCESO, marcadas en VERDE.
- Conserva las demás hojas del Excel.
Uso: python interfaz_cargar_excel.py                (abre la interfaz)
     python interfaz_cargar_excel.py archivo.xlsx   (modo consola)
"""
import os
import re
import sys
import shutil
import threading
import traceback
from copy import copy
from datetime import datetime

import openpyxl
from openpyxl.styles import PatternFill

from extractor_multiitem import ExtractorMultiItem

CARPETA = os.path.dirname(os.path.abspath(__file__))
VERDE = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
BASURA = re.compile(r'alexander|RFQ Solicitud|Recordatorio|^\s*MPW', re.I)


def _limpiar_desc(texto):
    return re.sub(r'^M[ÁA]S INFO:\s*', '', str(texto or '')).strip()


def _cod(v):
    try:
        return str(int(float(v)))
    except (ValueError, TypeError):
        return str(v)


def _num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else f
    except (ValueError, TypeError):
        return v


def procesar(ruta_excel, log=print):
    """Procesa el Excel y devuelve la ruta del Excel lleno (o None)."""
    ruta_excel = os.path.abspath(ruta_excel)
    if not os.path.exists(ruta_excel):
        log(f"No existe el archivo: {ruta_excel}")
        return None

    log("Ejecutando extractor (se abrirá Chrome, no lo cierres)...")
    extractor = ExtractorMultiItem()
    crudo = extractor.procesar_con_deepseek(ruta_excel)
    if not crudo or not os.path.exists(str(crudo)):
        log("No se generaron resultados (no hay filas por llenar o falló la extracción).")
        return None

    base = os.path.splitext(os.path.basename(ruta_excel))[0]
    base = re.sub(r'_LLENO_\d+_\d+$', '', base)
    salida = os.path.join(os.path.dirname(ruta_excel),
                          f"{base}_LLENO_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
    shutil.copy2(ruta_excel, salida)

    src = openpyxl.load_workbook(crudo).active
    sh = {c.value: i for i, c in enumerate(src[1])}
    res = {str(r[sh['N° PROCESO']]).strip(): r for r in src.iter_rows(min_row=2, values_only=True)}

    wb = openpyxl.load_workbook(salida)
    ws = wb[wb.sheetnames[0]]
    h = {c.value: i + 1 for i, c in enumerate(ws[1])}
    llenas, sin_dato, descartadas = 0, [], []
    extras = {}  # fila -> items extra

    for row in range(2, ws.max_row + 1):
        p = str(ws.cell(row, h['N° PROCESO']).value or '').strip()
        r = res.get(p)
        if not p:
            continue
        if not r or r[sh['codigo']] in (None, ''):
            sin_dato.append(p)
            continue
        desc = _limpiar_desc(r[sh['desc larga']])
        if BASURA.search(desc) or r[sh['can']] in (None, ''):
            descartadas.append(p)   # lectura no confiable: se deja vacío
            continue
        ws.cell(row, h['codigo'], _cod(r[sh['codigo']]))
        ws.cell(row, h['und'], r[sh['und']])
        ws.cell(row, h['can'], _num(r[sh['can']]))
        ws.cell(row, h['desc larga'], desc)
        llenas += 1
        if extractor.items_extra.get(p):
            extras[row] = (p, extractor.items_extra[p])
            # En procesos multi-item cada fila debe ser fiel a su item del portal:
            # el NOMBRE del item 1 es el de la tabla, no el título del proceso.
            nombre1 = extractor.items_todos[p][0].get('nombre')
            if nombre1:
                ws.cell(row, h['NOMBRE'], nombre1)

    # Filas nuevas (verdes) para los items 2..n, de abajo hacia arriba para no desfasar filas
    nuevas = 0
    for row in sorted(extras, reverse=True):
        p, items = extras[row]
        for k, it in enumerate(items, start=1):
            ws.insert_rows(row + k)
            nr = row + k
            for col in range(1, ws.max_column + 1):
                src_cell = ws.cell(row, col)
                dst = ws.cell(nr, col, src_cell.value)
                dst.number_format = src_cell.number_format
                dst.font = copy(src_cell.font)
                dst.alignment = copy(src_cell.alignment)
                dst.border = copy(src_cell.border)
            if it.get('nombre'):
                ws.cell(nr, h['NOMBRE'], it['nombre'])
            ws.cell(nr, h['codigo'], _cod(it['codigo']))
            ws.cell(nr, h['und'], it['und_medida'])
            ws.cell(nr, h['can'], _num(it['cantidad']))
            ws.cell(nr, h['desc larga'], it['descripcion_larga'] or it['nombre'])
            for col in range(1, ws.max_column + 1):
                ws.cell(nr, col).fill = VERDE
            nuevas += 1
    wb.save(salida)

    log(f"Filas llenas: {llenas}")
    if nuevas:
        log(f"Filas nuevas (verdes) por items adicionales: {nuevas} en {len(extras)} proceso(s): "
            + ', '.join(v[0] for v in extras.values()))
    for p, v in extractor.validacion_ds.items():
        log(f"Validación DeepSeek {p}: {v}")
    if descartadas:
        log(f"Lectura no confiable (se dejó vacío): {', '.join(descartadas)}")
    if sin_dato:
        log(f"Sin datos (revisar en el portal): {', '.join(sin_dato)}")
    log(f"Excel lleno: {salida}")
    return salida


def abrir_interfaz():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext

    root = tk.Tk()
    root.title("Manuelita - Llenado automático de Excel")
    root.geometry("640x460")
    root.configure(bg="white")

    ruta = tk.StringVar()
    tk.Label(root, text="Manuelita Automatización", font=("Segoe UI", 16, "bold"),
             bg="white", fg="#0b3d91").pack(pady=(14, 2))
    tk.Label(root, text="Carga el Excel y el sistema lo llena con los datos del portal",
             bg="white").pack()

    fila = tk.Frame(root, bg="white")
    fila.pack(fill="x", padx=16, pady=12)
    tk.Entry(fila, textvariable=ruta).pack(side="left", fill="x", expand=True)

    def elegir():
        f = filedialog.askopenfilename(initialdir=CARPETA, filetypes=[("Excel", "*.xlsx")])
        if f:
            ruta.set(f)

    tk.Button(fila, text="Cargar Excel", command=elegir, bg="#0b3d91", fg="white").pack(side="left", padx=6)

    caja = scrolledtext.ScrolledText(root, height=16, state="disabled")
    caja.pack(fill="both", expand=True, padx=16)

    def log(msg):
        def _w():
            caja.configure(state="normal")
            caja.insert("end", str(msg) + "\n")
            caja.see("end")
            caja.configure(state="disabled")
        root.after(0, _w)

    boton = tk.Button(root, text="EJECUTAR", bg="#0b3d91", fg="white",
                      font=("Segoe UI", 12, "bold"))
    boton.pack(pady=12)

    def trabajo():
        try:
            salida = procesar(ruta.get(), log)
            if salida:
                root.after(0, lambda: (messagebox.showinfo("Listo", f"Excel lleno:\n{salida}"),
                                       os.startfile(os.path.dirname(salida))))
            else:
                root.after(0, lambda: messagebox.showwarning("Aviso", "No se generó el Excel. Revisa el registro."))
        except Exception:
            log(traceback.format_exc())
        finally:
            root.after(0, lambda: boton.configure(state="normal"))

    def ejecutar():
        if not ruta.get():
            messagebox.showwarning("Falta Excel", "Primero carga el Excel.")
            return
        boton.configure(state="disabled")
        log(f"Procesando: {ruta.get()}")
        threading.Thread(target=trabajo, daemon=True).start()

    boton.configure(command=ejecutar)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        procesar(sys.argv[1])
    else:
        abrir_interfaz()
