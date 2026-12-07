"""Interfaz para cargar planos/correos de SIDOC (Word o texto pegado) y generar el Formato comercial."""
import ctypes
import logging
import os
import sys
import tkinter as tk
import traceback
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

import leer_sidoc as sd
from leer_planos import LOGS, TextoPegado, configurar_debug, log_debug

ICONO_APP = sd.BASE_DIR / "assets" / "icons" / "icono_sidoc.ico"
CARPETA_SPLASH = sd.BASE_DIR / "assets" / "images" / "pantalla_carga"
DURACION_SPLASH_MS = 60000  # máximo 1 minuto; cualquier clic o tecla la cierra antes
FUENTE = "Segoe UI"

# Identidad visual corporativa (Microsoft Fluent) - mismo estilo que SUPLOS
COLOR_FONDO = "#F0F4F9"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#E2E8F0"
COLOR_AZUL_MARINO = "#142C4C"
COLOR_AZUL = "#244D82"
COLOR_TEXTO = "#1E293B"
COLOR_TEXTO_SEC = "#64748B"


class HandlerTexto(logging.Handler):
    """Muestra los mensajes de debug en el cuadro de resultado de la interfaz."""

    def __init__(self, app):
        super().__init__(logging.DEBUG)
        self.app = app
        self.setFormatter(logging.Formatter("[%(levelname)s] %(funcName)s: %(message)s"))

    def emit(self, record):
        if self.app.debug_visible.get():
            self.app.log(self.format(record))


def poner_icono(ventana):
    """Pone el icono propio de SIDOC en la ventana y en la barra de tareas."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.sidoc")
    except (OSError, AttributeError):
        pass
    for icono in (
        ICONO_APP,
        sd.BASE_DIR.parent / "assets" / "icons" / "icono_sidoc.ico",
    ):
        if icono.exists():
            try:
                ventana.iconbitmap(default=str(icono))
                im = Image.open(icono).resize((64, 64), Image.LANCZOS)
                ventana._app_icon = ImageTk.PhotoImage(im)
                ventana.iconphoto(True, ventana._app_icon)
                return
            except (OSError, tk.TclError):
                pass

COLUMNAS = [
    ("proceso", "No. proceso", 130),
    ("estado", "Estado", 110),
    ("nombre", "Nombre del proceso", 330),
    ("cliente", "Cliente", 140),
    ("comprador", "Comprador", 170),
    ("limite", "Fecha y hora límite", 210),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        poner_icono(self)
        self.title("SIDOC - Generador de Formatos Comerciales")
        self.geometry("1200x750")
        self.minsize(1000, 600)
        
        # Estilo moderno
        style = ttk.Style(self)
        style.theme_use("clam")
        
        # Colores corporativos SIDOC (naranjas)
        color_principal = "#B84308"
        color_secundario = "#EA580C"
        color_hover = "#B04500"
        color_fondo = "#FFFFFF"
        
        # Configurar estilos personalizados
        style.configure("Header.TFrame", background=color_fondo)
        style.configure("HeaderTitle.TLabel", background=color_fondo, foreground=color_principal, 
                       font=("Segoe UI", 16, "bold"))
        style.configure("HeaderSub.TLabel", background=color_fondo, foreground="#666666", 
                       font=("Segoe UI", 9))
        style.configure("Section.TLabelframe", background=color_fondo, foreground=color_principal,
                       font=("Segoe UI", 10, "bold"))
        style.configure("Section.TLabelframe.Label", foreground=color_principal, 
                       font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton",
                 foreground=[("active", "white")],
                 background=[("active", color_hover)])
        
        self.configure(bg=color_fondo)
        
        sd.asegurar_carpeta_sidoc()
        self.planos = []
        self.plantilla = None
        self.ultimo_reporte = None

        # ===== HEADER MODERNO =====
        header = ttk.Frame(self, style="Header.TFrame", padding=(20, 15, 20, 15))
        header.pack(fill="x")
        
        # Logo y título
        titulo_frame = tk.Frame(header, bg=color_fondo)
        titulo_frame.pack(fill="x")
        
        ttk.Label(titulo_frame, text="📦 SIDOC", style="HeaderTitle.TLabel").pack(anchor="w")
        ttk.Label(titulo_frame, text="Generador de Formatos Comerciales - Abastyc", 
                 style="HeaderSub.TLabel").pack(anchor="w", pady=(2, 0))
        
        # Línea separadora
        tk.Frame(self, bg="#E5E7EB", height=2).pack(fill="x")
        
        # ===== CONTENEDOR PRINCIPAL =====
        contenedor = tk.Frame(self, bg=color_fondo)
        contenedor.pack(fill="both", expand=True, padx=20, pady=15)
        
        # ===== SECCIÓN 1: PLANTILLA =====
        plantilla_frame = ttk.LabelFrame(contenedor, text=" 📄 Plantilla del Formato ",
                                        style="Section.TLabelframe", padding=15)
        plantilla_frame.pack(fill="x", pady=(0, 10))
        
        plantilla_info = tk.Frame(plantilla_frame, bg=color_fondo)
        plantilla_info.pack(fill="x")
        
        tk.Label(plantilla_info, text="Plantilla actual:", font=("Segoe UI", 9, "bold"),
                bg=color_fondo, fg="#374151").pack(side="left", padx=(0, 10))
        
        self.lbl_plantilla = tk.Label(plantilla_info, text="(ninguna)", font=("Segoe UI", 9),
                                     bg=color_fondo, fg="#6B7280", anchor="w")
        self.lbl_plantilla.pack(side="left", fill="x", expand=True)
        
        btn_frame = tk.Frame(plantilla_frame, bg=color_fondo)
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(btn_frame, text="📁 Cambiar Plantilla", command=self.elegir_plantilla,
                  style="Primary.TButton").pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="📂 Abrir Carpeta Formatos", 
                  command=self.abrir_formatos).pack(side="left")
        
        # ===== SECCIÓN 2: CARGAR PLANOS =====
        planos_frame = ttk.LabelFrame(contenedor, text=" 📋 Cargar Planos ",
                                     style="Section.TLabelframe", padding=15)
        planos_frame.pack(fill="x", pady=(0, 10))
        
        # Botones de carga
        btns_carga = tk.Frame(planos_frame, bg=color_fondo)
        btns_carga.pack(fill="x", pady=(0, 10))
        
        ttk.Button(btns_carga, text="📄 Cargar desde Word", command=self.cargar_planos,
                  style="Primary.TButton").pack(side="left", padx=(0, 10))
        ttk.Button(btns_carga, text="🗑️ Quitar Planos", command=self.limpiar).pack(side="left", padx=(0, 10))
        self.btn_generar = tk.Button(btns_carga, text="⚡ GENERAR FORMATOS", command=self.generar,
                                    font=("Segoe UI", 10, "bold"), bg=color_secundario, fg="white",
                                    activebackground=color_hover, activeforeground="white",
                                    cursor="hand2", padx=20, pady=8, relief="flat", state="disabled")
        self.btn_generar.pack(side="left")
        
        ttk.Button(btns_carga, text="📊 Abrir Último Reporte", command=self.abrir_reporte).pack(side="right")
        
        # Área de texto pegado
        pegar = ttk.LabelFrame(planos_frame, 
            text=" O pegue aquí el correo / contenido del plano (hora 10:00 AM automática) ",
            padding=10)
        pegar.pack(fill="x", pady=(10, 0))
        
        txt_frame = tk.Frame(pegar, bg=color_fondo)
        txt_frame.pack(fill="both", expand=True)
        
        self.txt_pegado = tk.Text(txt_frame, height=5, font=("Consolas", 9), wrap="none",
                                 bg="#F9FAFB", relief="solid", bd=1)
        scroll_peg = tk.Scrollbar(txt_frame, command=self.txt_pegado.yview)
        self.txt_pegado.config(yscrollcommand=scroll_peg.set)
        self.txt_pegado.pack(side="left", fill="both", expand=True)
        scroll_peg.pack(side="right", fill="y")
        
        btns_pegar = tk.Frame(pegar, bg=color_fondo)
        btns_pegar.pack(fill="x", pady=(10, 0))
        
        ttk.Button(btns_pegar, text="✅ Cargar Texto Pegado", command=self.cargar_texto,
                  style="Primary.TButton").pack(side="left", padx=(0, 10))
        ttk.Button(btns_pegar, text="🗑️ Borrar Texto", 
                  command=lambda: self.txt_pegado.delete("1.0", "end")).pack(side="left")
        
        self.pegados = 0
        
        # ===== SECCIÓN 3: TABLA DE PROCESOS =====
        tabla_frame = ttk.LabelFrame(contenedor, text=" 📊 Procesos Cargados ",
                                    style="Section.TLabelframe", padding=15)
        tabla_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.tree = ttk.Treeview(tabla_frame, columns=[c[0] for c in COLUMNAS], show="headings", height=10)
        for clave, titulo, ancho in COLUMNAS:
            self.tree.heading(clave, text=titulo)
            self.tree.column(clave, width=ancho, anchor="w" if clave == "nombre" else "center")
        
        # Colores para diferenciar estados
        self.tree.tag_configure("existe", foreground="#9CA3AF")
        self.tree.tag_configure("nuevo", foreground=color_principal, font=("Segoe UI", 9, "bold"))
        self.tree.bind("<Double-1>", self.abrir_formato)
        
        scrollbar_y = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(tabla_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        tabla_frame.grid_rowconfigure(0, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)
        
        # ===== SECCIÓN 4: LOG Y RESULTADO =====
        log_frame = ttk.LabelFrame(contenedor, text=" 📝 Resultado y Logs ",
                                  style="Section.TLabelframe", padding=15)
        log_frame.pack(fill="both", expand=True)
        
        # Controles de log
        ctrl_log = tk.Frame(log_frame, bg=color_fondo)
        ctrl_log.pack(fill="x", pady=(0, 10))
        
        self.debug_visible = tk.BooleanVar(value=False)
        ttk.Checkbutton(ctrl_log, text="🔍 Mostrar Debug", variable=self.debug_visible).pack(side="left")
        
        ttk.Button(ctrl_log, text="🗑️ Limpiar", command=self.limpiar_log).pack(side="right", padx=(10, 0))
        ttk.Button(ctrl_log, text="📄 Abrir Log Debug", 
                  command=lambda: os.startfile(self.archivo_log)).pack(side="right")
        
        # Área de texto del log
        txt_container = tk.Frame(log_frame, bg=color_fondo)
        txt_container.pack(fill="both", expand=True)
        
        self.txt = tk.Text(txt_container, height=8, font=("Consolas", 9), state="disabled", 
                          bg="#F9FAFB", relief="solid", bd=1, wrap="word")
        scroll_txt = tk.Scrollbar(txt_container, command=self.txt.yview)
        self.txt.config(yscrollcommand=scroll_txt.set)
        
        self.txt.pack(side="left", fill="both", expand=True)
        scroll_txt.pack(side="right", fill="y")

        self.archivo_log = configurar_debug("interfaz_sidoc")
        log_debug.addHandler(HandlerTexto(self))
        log_debug.info("=== Interfaz SIDOC iniciada ===")

        try:
            self.set_plantilla(sd.buscar_plantilla())
        except ValueError as e:
            log_debug.warning("No se encontró la plantilla automáticamente: %s", e)
            self.log(str(e))
        planos = sd.buscar_planos()
        if planos:
            self.agregar(planos)

    def report_callback_exception(self, tipo, valor, tb):
        log_debug.error("Error inesperado en la interfaz:\n%s", "".join(traceback.format_exception(tipo, valor, tb)))
        messagebox.showerror("Error inesperado", f"{valor}\n\nEl detalle quedó en:\n{self.archivo_log}")

    def limpiar_log(self):
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")

    def log(self, texto):
        self.txt.configure(state="normal")
        self.txt.insert("end", texto + "\n")
        self.txt.see("end")
        self.txt.configure(state="disabled")
        self.update_idletasks()

    def set_plantilla(self, ruta):
        self.plantilla = Path(ruta)
        self.lbl_plantilla.configure(text=str(self.plantilla))
        self.refrescar_tabla()

    def elegir_plantilla(self):
        ruta = filedialog.askopenfilename(
            title="Seleccione la plantilla del formato",
            initialdir=sd.CARPETA,
            filetypes=[("Word", "*.docx")],
        )
        if ruta:
            self.set_plantilla(ruta)

    def cargar_planos(self):
        rutas = filedialog.askopenfilenames(
            title="Seleccione el plano (Word)",
            initialdir=sd.CARPETA,
            filetypes=[("Word", "*.docx")],
        )
        self.agregar(map(Path, rutas))

    def cargar_texto(self):
        texto = self.txt_pegado.get("1.0", "end").strip("\r\n")
        if not texto.strip():
            messagebox.showwarning("Sin texto", "Pegue primero el contenido del correo o plano de SIDOC.")
            return
        self.pegados += 1
        nombre = f"Texto pegado {self.pegados}"
        copia = LOGS / f"{datetime.now():%Y%m%d-%H%M%S} SIDOC {nombre}.txt"
        copia.write_text(texto, encoding="utf-8")
        log_debug.info("Cargar texto SIDOC: '%s' (%d caracteres). Copia: %s", nombre, len(texto), copia)
        if self.agregar([TextoPegado(texto, nombre)]):
            self.txt_pegado.delete("1.0", "end")

    def agregar(self, fuentes):
        agregados = 0
        for fuente in fuentes:
            if any(p["ruta"] == fuente for p in self.planos):
                continue
            log_debug.info("Leyendo '%s'", fuente.name)
            try:
                procesos = sd.leer_fuente(fuente)
            except Exception as e:
                log_debug.exception("Error leyendo '%s'", fuente.name)
                messagebox.showerror(
                    "Error al leer",
                    f"No se pudo leer '{fuente.name}':\n{e}\n\nDetalle en: {self.archivo_log}",
                )
                continue
            if not procesos:
                log_debug.warning("'%s' rechazado: 0 procesos", fuente.name)
                messagebox.showwarning(
                    "Sin procesos",
                    f"No se encontraron procesos de SIDOC en '{fuente.name}'.\n\n"
                    "Verifique que el texto incluya el número de Solicitud (ej. SC-00071022) y la Fecha límite.",
                )
                continue
            self.planos.append({"ruta": fuente, "procesos": procesos})
            agregados += 1
        self.refrescar_tabla()
        return agregados

    def limpiar(self):
        self.planos.clear()
        self.refrescar_tabla()

    def refrescar_tabla(self):
        self.tree.delete(*self.tree.get_children())
        nuevos = 0
        for plano in self.planos:
            for p in plano["procesos"]:
                existe = (sd.FORMATOS / sd.nombre_archivo(p["proceso"])).exists()
                nuevos += not existe
                self.tree.insert(
                    "",
                    "end",
                    tags=("existe",) if existe else ("nuevo",),
                    values=(
                        p["proceso"],
                        "✓ Ya generado" if existe else "🆕 Nuevo",
                        p["nombre"],
                        p["cliente"],
                        p["comprador"],
                        p["fecha_limite"],
                    ),
                )
        # Actualizar estado del botón generar
        if nuevos and self.plantilla:
            self.btn_generar.configure(state="normal")
        else:
            self.btn_generar.configure(state="disabled")

    def generar(self):
        self.configure(cursor="watch")
        self.log(f"--- {datetime.now():%m/%d/%Y %I:%M:%S %p} ---")
        try:
            log_debug.info("Generar formatos SIDOC de %d fuente(s)", len(self.planos))
            reporte, self.ultimo_reporte = sd.procesar(
                [p["ruta"] for p in self.planos], self.plantilla, log=self.log
            )
            log_debug.info(
                "Resultado SIDOC: generados=%s, omitidos=%s",
                [g["archivo"] for g in reporte["generados"]],
                reporte["omitidos"],
            )
        except Exception as e:
            log_debug.exception("Error al generar formatos SIDOC")
            messagebox.showerror("Error", f"{e}\n\nDetalle en: {self.archivo_log}")
            return
        finally:
            self.configure(cursor="")
        if reporte["generados"]:
            messagebox.showinfo("Formatos generados", "\n".join(g["archivo"] for g in reporte["generados"]))
        self.refrescar_tabla()

    def abrir_formato(self, _evento):
        sel = self.tree.selection()
        if sel:
            archivo = sd.FORMATOS / sd.nombre_archivo(str(self.tree.item(sel[0])["values"][0]))
            if archivo.exists():
                os.startfile(archivo)

    def abrir_formatos(self):
        sd.FORMATOS.mkdir(parents=True, exist_ok=True)
        os.startfile(sd.FORMATOS)

    def abrir_reporte(self):
        reporte = self.ultimo_reporte or max(sd.REPORTES.glob("*.json"), default=None, key=os.path.getmtime)
        if reporte:
            os.startfile(reporte)
        else:
            messagebox.showinfo("Sin reportes", "Todavía no hay reportes.")


if __name__ == "__main__":
    App().mainloop()
