"""Interfaz para cargar planos/correos de SIDOC (Word o texto pegado) y generar el Formato comercial."""
import ctypes
import logging
import os
import tkinter as tk
import traceback
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

import leer_sidoc as sd
from leer_planos import LOGS, TextoPegado, configurar_debug, log_debug


class HandlerTexto(logging.Handler):
    """Muestra los mensajes de debug en el cuadro de resultado de la interfaz."""

    def __init__(self, app):
        super().__init__(logging.DEBUG)
        self.app = app
        self.setFormatter(logging.Formatter("[%(levelname)s] %(funcName)s: %(message)s"))

    def emit(self, record):
        if self.app.debug_visible.get():
            self.app.log(self.format(record))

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
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.sidoc")
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.title("Lector de planos SIDOC")
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.sidoc")
        except (OSError, AttributeError):
            pass
        icono = sd.BASE_DIR / "multimedia" / "icono_sidoc.ico"
        if icono.exists():
            try:
                self.iconbitmap(default=str(icono))
                self._app_icon = ImageTk.PhotoImage(Image.open(icono).resize((64, 64), Image.LANCZOS))
                self.iconphoto(True, self._app_icon)
            except (OSError, tk.TclError):
                pass
        self.geometry("1150x720")
        self.minsize(900, 560)
        ttk.Style(self).theme_use("clam")

        sd.asegurar_carpeta_sidoc()
        self.planos = []
        self.plantilla = None
        self.ultimo_reporte = None

        barra = ttk.Frame(self, padding=10)
        barra.pack(fill="x")
        ttk.Label(barra, text="Plantilla:", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.lbl_plantilla = ttk.Label(barra, text="(ninguna)", foreground="#555")
        self.lbl_plantilla.pack(side="left", padx=6)
        ttk.Button(barra, text="Cambiar plantilla...", command=self.elegir_plantilla).pack(side="left", padx=4)
        ttk.Button(barra, text="Abrir carpeta de formatos", command=self.abrir_formatos).pack(side="right")

        acciones = ttk.Frame(self, padding=(10, 0))
        acciones.pack(fill="x")
        ttk.Button(acciones, text="Cargar plano (Word)...", command=self.cargar_planos).pack(side="left")
        ttk.Button(acciones, text="Quitar planos", command=self.limpiar).pack(side="left", padx=6)
        self.btn_generar = ttk.Button(acciones, text="Generar formato", command=self.generar, state="disabled")
        self.btn_generar.pack(side="left", padx=6)
        ttk.Button(acciones, text="Abrir último reporte", command=self.abrir_reporte).pack(side="right")

        pegar = ttk.LabelFrame(
            self,
            text=" O pegue aquí el correo / contenido del plano de SIDOC (se asignará hora 10:00:00 am a la fecha límite) ",
            padding=6,
        )
        pegar.pack(fill="x", padx=10, pady=(8, 0))
        self.txt_pegado = tk.Text(pegar, height=6, font=("Consolas", 9), wrap="none")
        self.txt_pegado.pack(side="left", fill="x", expand=True)
        botones = ttk.Frame(pegar)
        botones.pack(side="left", fill="y", padx=(6, 0))
        ttk.Button(botones, text="Cargar texto pegado", command=self.cargar_texto).pack(fill="x")
        ttk.Button(botones, text="Borrar texto", command=lambda: self.txt_pegado.delete("1.0", "end")).pack(
            fill="x", pady=4
        )
        self.pegados = 0

        tabla = ttk.Frame(self, padding=10)
        tabla.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tabla, columns=[c[0] for c in COLUMNAS], show="headings", height=8)
        for clave, titulo, ancho in COLUMNAS:
            self.tree.heading(clave, text=titulo)
            self.tree.column(clave, width=ancho, anchor="w" if clave == "nombre" else "center")
        self.tree.tag_configure("existe", foreground="#999")
        self.tree.bind("<Double-1>", self.abrir_formato)
        barra_y = ttk.Scrollbar(tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        barra_y.pack(side="right", fill="y")

        cab = ttk.Frame(self, padding=(10, 0, 10, 2))
        cab.pack(fill="x")
        ttk.Label(
            cab,
            text="Resultado (doble clic en un proceso generado para abrir su formato):",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        self.debug_visible = tk.BooleanVar(value=False)
        ttk.Checkbutton(cab, text="Mostrar debug", variable=self.debug_visible).pack(side="left", padx=12)
        ttk.Button(cab, text="Abrir log de debug", command=lambda: os.startfile(self.archivo_log)).pack(side="right")
        ttk.Button(cab, text="Limpiar resultado", command=self.limpiar_log).pack(side="right", padx=6)
        self.txt = tk.Text(self, height=9, font=("Consolas", 9), state="disabled", background="#f7f7f7")
        self.txt.pack(fill="both", padx=10, pady=(0, 10))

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
                    tags=("existe",) if existe else (),
                    values=(
                        p["proceso"],
                        "Ya generado" if existe else "Nuevo",
                        p["nombre"],
                        p["cliente"],
                        p["comprador"],
                        p["fecha_limite"],
                    ),
                )
        self.btn_generar.configure(state="normal" if nuevos and self.plantilla else "disabled")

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
