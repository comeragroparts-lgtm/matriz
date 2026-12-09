"""
Interfaz simple: cargar Excel -> ejecutar extractor -> obtener Excel lleno.
Usa extractor_multiitem.py (hereda de extractor_deepseek_api.py sin modificarlo).
- Procesos con VARIOS items: el item 1 va en la fila del proceso y los demás se agregan como
  filas nuevas, bajo el mismo N° PROCESO, marcadas en VERDE.
- Conserva las demás hojas del Excel.
Uso: python interfaz_manuelita.py                (abre la interfaz)
     python interfaz_manuelita.py archivo.xlsx   (modo consola)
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
PLANTILLA_NOMBRE = "Plantilla Excel Manuelita.xlsx"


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


def procesar(ruta_excel, log=print, actualizar_progreso=None):
    """Procesa el Excel y devuelve la ruta del Excel lleno (o None)."""
    ruta_excel = os.path.abspath(ruta_excel)
    if not os.path.exists(ruta_excel):
        log(f"Archivo no encontrado: {ruta_excel}", "error")
        return None

    if actualizar_progreso:
        actualizar_progreso(15, "Iniciando navegador...")
    log("Iniciando navegador Chrome (en segundo plano)...", "info")
    
    extractor = ExtractorMultiItem()
    
    if actualizar_progreso:
        actualizar_progreso(30, "Extrayendo datos del portal...")
    
    crudo = extractor.procesar_con_deepseek(ruta_excel)
    
    if not crudo or not os.path.exists(str(crudo)):
        log("No hay registros por procesar o falló la extracción", "warning")
        return None

    if actualizar_progreso:
        actualizar_progreso(70, "Generando Excel con resultados...")
    log("Generando Excel con resultados...", "info")
    
    salida = os.path.join(os.path.dirname(ruta_excel),
                          f"Excel Cargado - {datetime.now():%Y%m%d_%H%M%S}.xlsx")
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

    if actualizar_progreso:
        actualizar_progreso(95, "Finalizando...")

    log(f"✅ Filas procesadas exitosamente: {llenas}", "success")
    if nuevas:
        log(f"✅ Filas adicionales (items múltiples): {nuevas} en {len(extras)} proceso(s)", "success")
        log(f"   Procesos multi-item: {', '.join(v[0] for v in extras.values())}", "info")
    for p, v in extractor.validacion_ds.items():
        log(f"ℹ️  Validación DeepSeek proceso {p}: {v}", "info")
    if descartadas:
        log(f"⚠️  Lectura no confiable (dejados vacíos): {', '.join(descartadas)}", "warning")
    if sin_dato:
        log(f"⚠️  Sin datos en portal (revisar manualmente): {', '.join(sin_dato)}", "warning")
    log(f"📁 Excel generado: {os.path.basename(salida)}", "success")
    return salida


def abrir_interfaz():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext

    root = tk.Tk()
    root.title("Manuelita - Extractor Automatizado")
    root.geometry("800x650")
    root.minsize(700, 600)  # Tamaño mínimo para que los botones siempre sean visibles
    root.configure(bg="#0F766E")  # Verde Manuelita
    
    # Variables
    ruta = tk.StringVar()
    ultimo_excel_lleno = tk.StringVar()

    # Marco principal con padding
    main_frame = tk.Frame(root, bg="white", relief="flat")
    main_frame.pack(fill="both", expand=True, padx=3, pady=3)

    # Header elegante
    header = tk.Frame(main_frame, bg="#0F766E", height=100)
    header.pack(fill="x")
    header.pack_propagate(False)
    
    tk.Label(header, text="🏭 MANUELITA", font=("Segoe UI", 20, "bold"),
             bg="#0F766E", fg="white").pack(pady=(15, 0))
    tk.Label(header, text="Sistema de Extracción Automatizada de Procesos", 
             font=("Segoe UI", 10), bg="#0F766E", fg="#99F6E4").pack()

    # Área de contenido
    content = tk.Frame(main_frame, bg="white")
    content.pack(fill="both", expand=True, padx=20, pady=20)

    # Sección 1: Plantilla
    sec_plantilla = tk.LabelFrame(content, text="📋 PASO 1: Obtener Plantilla", 
                                   font=("Segoe UI", 11, "bold"), bg="white", 
                                   fg="#0F766E", relief="solid", bd=2)
    sec_plantilla.pack(fill="x", pady=(0, 15))
    
    tk.Label(sec_plantilla, text="Descarga la plantilla Excel y llena los N° de Proceso", 
             bg="white", fg="#666", font=("Segoe UI", 9)).pack(pady=10, padx=15, anchor="w")
    
    def descargar_plantilla():
        try:
            plantilla_origen = os.path.join(CARPETA, "exel de prueba.xlsx")
            if not os.path.exists(plantilla_origen):
                messagebox.showerror("Error", "No se encuentra la plantilla base")
                return
            
            destino = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx")],
                initialfile=PLANTILLA_NOMBRE,
                title="Guardar plantilla como..."
            )
            
            if destino:
                shutil.copy2(plantilla_origen, destino)
                messagebox.showinfo("✅ Plantilla Descargada", 
                                    f"Plantilla guardada en:\n{destino}\n\n"
                                    "Llénala con los N° de Proceso y vuelve a cargarla aquí.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo descargar plantilla:\n{e}")
    
    tk.Button(sec_plantilla, text="📥 Descargar Plantilla Excel", 
              command=descargar_plantilla, bg="#0D9488", fg="white",
              font=("Segoe UI", 10, "bold"), relief="flat", padx=20, pady=8,
              cursor="hand2").pack(pady=10)

    # Sección 2: Cargar Excel
    sec_cargar = tk.LabelFrame(content, text="📂 PASO 2: Cargar Excel de Carga", 
                                font=("Segoe UI", 11, "bold"), bg="white", 
                                fg="#0F766E", relief="solid", bd=2)
    sec_cargar.pack(fill="x", pady=(0, 15))
    
    fila = tk.Frame(sec_cargar, bg="white")
    fila.pack(fill="x", padx=15, pady=10)
    
    entry_ruta = tk.Entry(fila, textvariable=ruta, font=("Segoe UI", 9), 
                          relief="solid", bd=1)
    entry_ruta.pack(side="left", fill="x", expand=True, ipady=4)

    def elegir():
        f = filedialog.askopenfilename(initialdir=CARPETA, 
                                       filetypes=[("Excel", "*.xlsx")],
                                       title="Selecciona Excel de Carga")
        if f:
            ruta.set(f)
            log("✅ Excel cargado: " + os.path.basename(f), "success")

    tk.Button(fila, text="Buscar", command=elegir, bg="#0D9488", fg="white",
              font=("Segoe UI", 9, "bold"), relief="flat", padx=15,
              cursor="hand2").pack(side="left", padx=(10, 0))

    # Logs con estilo
    log_frame = tk.LabelFrame(content, text="📊 Registro de Actividad", 
                              font=("Segoe UI", 11, "bold"), bg="white",
                              fg="#0F766E", relief="solid", bd=2)
    log_frame.pack(fill="both", expand=True, pady=(0, 15))
    
    # Barra de progreso
    progress_frame = tk.Frame(log_frame, bg="white")
    progress_frame.pack(fill="x", padx=10, pady=(10, 5))
    
    progress_label = tk.Label(progress_frame, text="Listo para comenzar", 
                              font=("Segoe UI", 9), bg="white", fg="#666")
    progress_label.pack(anchor="w")
    
    from tkinter import ttk
    progress_bar = ttk.Progressbar(progress_frame, mode='determinate', 
                                   length=400, style="green.Horizontal.TProgressbar")
    progress_bar.pack(fill="x", pady=5)
    
    # Configurar estilo de la barra
    style = ttk.Style()
    style.theme_use('default')
    style.configure("green.Horizontal.TProgressbar", 
                    troughcolor='#E5E7EB',
                    background='#0F766E',
                    bordercolor='#0F766E',
                    lightcolor='#0D9488',
                    darkcolor='#0F766E')
    
    progress_percent = tk.Label(progress_frame, text="0%", 
                                font=("Segoe UI", 9, "bold"), bg="white", fg="#0F766E")
    progress_percent.pack(anchor="e")
    
    caja = scrolledtext.ScrolledText(log_frame, height=8, state="disabled",
                                      bg="#F9FAFB", fg="#1F2937", 
                                      font=("Consolas", 9), relief="flat",
                                      wrap="word")
    caja.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    # Tags para colores
    caja.tag_config("success", foreground="#059669", font=("Consolas", 9, "bold"))
    caja.tag_config("error", foreground="#DC2626", font=("Consolas", 9, "bold"))
    caja.tag_config("warning", foreground="#D97706", font=("Consolas", 9, "bold"))
    caja.tag_config("info", foreground="#0284C7", font=("Consolas", 9))
    caja.tag_config("header", foreground="#0F766E", font=("Consolas", 10, "bold"))

    def log(msg, tipo="info"):
        def _w():
            caja.configure(state="normal")
            timestamp = datetime.now().strftime("%H:%M:%S")
            prefix = ""
            if tipo == "success": prefix = "✅"
            elif tipo == "error": prefix = "❌"
            elif tipo == "warning": prefix = "⚠️"
            elif tipo == "info": prefix = "ℹ️"
            elif tipo == "header": prefix = "═══"
            
            caja.insert("end", f"[{timestamp}] {prefix} ", tipo)
            caja.insert("end", f"{msg}\n")
            caja.see("end")
            caja.configure(state="disabled")
        root.after(0, _w)
    
    def actualizar_progreso(porcentaje, texto="Procesando..."):
        def _w():
            progress_bar['value'] = porcentaje
            progress_percent.config(text=f"{int(porcentaje)}%")
            progress_label.config(text=texto)
        root.after(0, _w)
    
    # Botones de acción
    botones_frame = tk.Frame(content, bg="white")
    botones_frame.pack(fill="x")
    
    boton_ejecutar = tk.Button(botones_frame, text="🚀 EJECUTAR EXTRACCIÓN", 
                                bg="#0F766E", fg="white",
                                font=("Segoe UI", 12, "bold"), relief="flat",
                                padx=30, pady=12, cursor="hand2")
    boton_ejecutar.pack(side="left", expand=True, fill="x", padx=(0, 5))
    
    boton_abrir = tk.Button(botones_frame, text="📂 Abrir Excel Cargado", 
                            bg="#0D9488", fg="white",
                            font=("Segoe UI", 10, "bold"), relief="flat",
                            padx=20, pady=12, cursor="hand2", state="disabled")
    boton_abrir.pack(side="left", expand=True, fill="x", padx=(5, 0))

    def abrir_resultado():
        if ultimo_excel_lleno.get() and os.path.exists(ultimo_excel_lleno.get()):
            os.startfile(ultimo_excel_lleno.get())
        else:
            messagebox.showwarning("Sin resultado", "Primero ejecuta una extracción")

    boton_abrir.configure(command=abrir_resultado)

    def trabajo():
        try:
            actualizar_progreso(0, "Iniciando...")
            log("═══ INICIANDO PROCESO DE EXTRACCIÓN ═══", "header")
            log(f"Excel de entrada: {os.path.basename(ruta.get())}", "info")
            
            actualizar_progreso(10, "Configurando navegador...")
            
            # Wrapper para log con progreso
            def log_progreso(msg, tipo="info"):
                log(msg, tipo)
            
            salida = procesar(ruta.get(), log_progreso, actualizar_progreso)
            
            if salida:
                actualizar_progreso(100, "✅ Completado")
                ultimo_excel_lleno.set(salida)
                boton_abrir.configure(state="normal")
                log("═══ PROCESO COMPLETADO EXITOSAMENTE ═══", "header")
                root.after(0, lambda: messagebox.showinfo("✅ Completado", 
                    f"Excel listo:\n{os.path.basename(salida)}\n\n"
                    "Usa el botón 'Abrir Excel Cargado' para verlo."))
            else:
                actualizar_progreso(0, "Error - No se generó Excel")
                log("No se generó el Excel. Revisa el registro.", "error")
                root.after(0, lambda: messagebox.showwarning("Aviso", 
                    "No se generó el Excel. Revisa el registro de actividad."))
        except Exception as e:
            actualizar_progreso(0, "Error crítico")
            log(f"ERROR CRÍTICO: {str(e)}", "error")
            log(traceback.format_exc(), "error")
        finally:
            root.after(0, lambda: boton_ejecutar.configure(state="normal", 
                text="🚀 EJECUTAR EXTRACCIÓN"))

    def ejecutar():
        if not ruta.get():
            messagebox.showwarning("Falta Excel", "Primero carga el Excel de Carga.")
            return
        boton_ejecutar.configure(state="disabled", text="⏳ Procesando...")
        caja.configure(state="normal")
        caja.delete(1.0, "end")
        caja.configure(state="disabled")
        progress_bar['value'] = 0
        progress_percent.config(text="0%")
        progress_label.config(text="Iniciando...")
        threading.Thread(target=trabajo, daemon=True).start()

    boton_ejecutar.configure(command=ejecutar)
    
    # Log inicial
    log("═══ SISTEMA LISTO ═══", "header")
    log("Descarga la plantilla, llénala y cárgala aquí", "info")
    
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        procesar(sys.argv[1])
    else:
        abrir_interfaz()
