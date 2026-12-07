"""Interfaz para cargar planos/correos de SIDOC (Word) y generar el Formato comercial de cada proceso."""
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

import ayuda_sidoc
import leer_sidoc as sd
from leer_planos import LOGS, configurar_debug, log_debug

ICONO_APP = sd.BASE_DIR / "assets" / "icons" / "icono_sidoc.ico"
CARPETA_SPLASH = sd.BASE_DIR / "assets" / "images" / "pantalla_carga_sidoc"  # Pantalla específica para SIDOC
CARPETA_AYUDA = sd.BASE_DIR / "assets" / "images" / "instructivo sidoc"
DURACION_SPLASH_MS = 60000  # máximo 1 minuto; cualquier clic o tecla la cierra antes
FUENTE = "Segoe UI"

# Identidad visual corporativa (Microsoft Fluent) - mismo estilo que Exiros
COLOR_FONDO = "#F0F4F9"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#E2E8F0"
COLOR_AZUL_MARINO = "#142C4C"
COLOR_AZUL = "#244D82"
COLOR_TEXTO = "#1E293B"
COLOR_TEXTO_SEC = "#64748B"

COLUMNAS = [
    ("proceso", "No. proceso", 130),
    ("estado", "Estado", 110),
    ("nombre", "Nombre del proceso", 330),
    ("cliente", "Cliente", 150),
    ("comprador", "Comprador", 170),
    ("limite", "Fecha límite", 200),
]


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
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.SIDOC")
    except (OSError, AttributeError):
        pass
    for icono in (
        ICONO_APP,
        sd.BASE_DIR.parent / "multimedia" / "icono_sidoc.ico",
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
    ("proceso", "No. proceso", 130), ("estado", "Estado", 110), ("nombre", "Nombre del proceso", 330),
    ("cliente", "Cliente", 150), ("comprador", "Comprador", 170), ("limite", "Fecha límite", 200),
]

def area_trabajo():
    """Área útil de la pantalla (sin la barra de tareas); None si no se puede consultar."""
    try:
        rect = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):  # SPI_GETWORKAREA
            return rect.left, rect.top, rect.right, rect.bottom
    except (OSError, AttributeError):
        pass
    return None


def cargar_logo(ruta, lado=64):
    """Carga un icono/logo para Tkinter (PhotoImage); None si no existe."""
    try:
        if str(ruta).lower().endswith(".ico"):
            imagen = Image.open(ruta)
            imagen.load()
            foto = ImageTk.PhotoImage(imagen.resize((lado, lado), Image.LANCZOS))
        else:
            imagen = Image.open(ruta).convert("RGBA")
            imagen.thumbnail((lado, lado), Image.LANCZOS)
            lienzo = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
            lienzo.paste(imagen, ((lado - imagen.width) // 2, (lado - imagen.height) // 2), imagen)
            foto = ImageTk.PhotoImage(lienzo)
        foto._ruta = str(ruta)
        return foto
    except (OSError, ValueError):
        return None


def estilo_tema(app):
    """Configura el tema visual (colores, tipografía, botones) igual que la interfaz de Exiros."""
    estilo = ttk.Style(app)
    estilo.theme_use("clam")
    app.configure(bg=COLOR_FONDO)
    estilo.configure(".", font=(FUENTE, 10), background=COLOR_FONDO, foreground=COLOR_TEXTO,
                     borderwidth=0, focuscolor=COLOR_BORDE)
    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("Tarjeta.TFrame", background=COLOR_TARJETA)
    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO)
    estilo.configure("Info.TLabel", background=COLOR_TARJETA, foreground=COLOR_TEXTO_SEC, font=(FUENTE, 9))
    estilo.configure("TCheckbutton", background=COLOR_TARJETA, foreground=COLOR_TEXTO)

    def boton(nombre, fondo, texto, hover, pressed, disabled_fondo="#E2E8F0", disabled_texto="#94A3B8"):
        estilo.configure(nombre, font=(FUENTE, 10, "bold"), padding=(14, 8), background=fondo,
                         foreground=texto, borderwidth=0, focusthickness=0, relief="flat")
        estilo.map(nombre, background=[("pressed", pressed), ("active", hover), ("disabled", disabled_fondo)],
                   foreground=[("disabled", disabled_texto)])

    boton("BotonPrincipal.TButton", COLOR_AZUL_MARINO, "#FFFFFF", COLOR_AZUL, "#0F1F38")
    boton("BotonSecundario.TButton", COLOR_TARJETA, COLOR_AZUL_MARINO, "#F1F5F9", COLOR_BORDE)
    boton("BotonPeligro.TButton", "#FFFFFF", "#B91C1C", "#FEF2F2", "#FECACA")
    boton("BotonSecundarioClaro.TButton", "#FFFFFF", COLOR_AZUL_MARINO, "#E2E8F0", "#CBD5E1")

    estilo.configure("Tablero.Treeview", background=COLOR_TARJETA, fieldbackground=COLOR_TARJETA,
                     foreground=COLOR_TEXTO, borderwidth=0, rowheight=30, font=(FUENTE, 10))
    estilo.configure("Tablero.Treeview.Heading", background=COLOR_AZUL_MARINO, foreground="#FFFFFF",
                     font=(FUENTE, 10, "bold"), relief="flat", padding=(6, 8))
    estilo.map("Tablero.Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", COLOR_TEXTO)])
    estilo.map("Tablero.Treeview.Heading", background=[("active", COLOR_AZUL_MARINO)])
    estilo.configure("Vertical.TScrollbar", background="#CBD5E1", troughcolor=COLOR_BORDE, borderwidth=0,
                     arrowcolor=COLOR_AZUL_MARINO, relief="flat")


def tarjeta(padre, titulo=None, relleno=14):
    """Tarjeta blanca con borde suave y título opcional en la fila 0."""
    sombra = tk.Frame(padre, bg=COLOR_BORDE, padx=1, pady=1)
    cuerpo = tk.Frame(sombra, bg=COLOR_TARJETA)
    cuerpo.pack(fill="both", expand=True, padx=4, pady=4)
    if titulo:
        tk.Label(cuerpo, text=titulo, font=(FUENTE, 10, "bold"), fg=COLOR_AZUL_MARINO,
                 bg=COLOR_TARJETA, anchor="w").grid(row=0, column=0, sticky="ew",
                                                     padx=relleno, pady=(relleno, 2))
    return sombra, cuerpo


class HandlerTexto(logging.Handler):
    """Muestra los mensajes de debug en el cuadro de resultado de la interfaz."""

    def __init__(self, app):
        super().__init__(logging.DEBUG)
        self.app = app
        self.setFormatter(logging.Formatter("[%(levelname)s] %(funcName)s: %(message)s"))

    def emit(self, record):
        if self.app.debug_visible.get():
            self.app.log(self.format(record))


class App(tk.Tk):
    def __init__(self):
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.SIDOC")
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.title("SIDOC - Generador de Formatos Comerciales")
        poner_icono(self)
        self.geometry("1150x720")
        self.minsize(900, 560)
        ttk.Style(self).theme_use("clam")
        estilo_tema(self)

        self.planos = []
        self.plantilla = None
        self.ultimo_reporte = None
        self._splash = None
        self._mostrar_splash()

        barra = ttk.Frame(self, padding=10)
    # ---------- Pantalla de carga (video) ----------
    def _mostrar_splash(self):
        carpetas = [CARPETA_SPLASH, sd.BASE_DIR.parent / "multimedia" / "pantalla_carga"]
        if getattr(sys, "frozen", False):
            carpetas.append(Path(sys._MEIPASS) / "multimedia" / "pantalla_carga")
        frames = []
        for carpeta in carpetas:
            frames = sorted(carpeta.glob("*.jpg"))
            if frames:
                break
        if not frames:
            self._crear_interfaz()
            return
        try:
            with Image.open(frames[0]) as sondeo:
                ancho, alto = sondeo.size
        except OSError:
            self._crear_interfaz()
            return

        area = area_trabajo() or (0, 0, self.winfo_screenwidth(), self.winfo_screenheight())
        izq, arriba, der, abajo = area
        disp_w, disp_h = der - izq, abajo - arriba
        escala = min(disp_w * 0.9 / ancho, disp_h * 0.85 / alto, 0.9)
        tam = (max(320, int(ancho * escala)), max(240, int(alto * escala)))

        icono_ruta = next((p for p in (ICONO_APP, sd.BASE_DIR.parent / "multimedia" / "dddddd.ico") if p.exists()), None)
        logo = cargar_logo(icono_ruta, 64) if icono_ruta else None
        ancho_ventana = max(tam[0], 480)
        alto_ventana = tam[1] + (140 if logo is not None else 60)
        x = izq + max(0, (disp_w - ancho_ventana) // 2)
        y = arriba + max(0, (disp_h - alto_ventana) // 2)
        self.geometry(f"{ancho_ventana}x{alto_ventana}+{x}+{y}")

        self._splash = {"archivos": frames, "indice": 0, "inicio": datetime.now(), "terminado": False,
                        "tam": tam, "actual": None, "logo": logo}
        fondo = tk.Frame(self, bg=COLOR_AZUL_MARINO)
        fondo.pack(fill="both", expand=True)
        if logo is not None:
            tk.Label(fondo, image=logo, bg=COLOR_AZUL_MARINO).pack(pady=(16, 4))
        self._splash["label"] = tk.Label(fondo, bg=COLOR_AZUL_MARINO)
        self._splash["label"].pack()
        tk.Label(fondo, text="Generador SIDOC - Abastyc", font=(FUENTE, 12, "bold"), fg="#FFFFFF",
                 bg=COLOR_AZUL_MARINO).pack(pady=(4, 2))
        tk.Label(fondo, text="AGROPARTS  ·  Pulse cualquier tecla o haga clic para continuar",
                 font=(FUENTE, 9), fg="#CBD5E1", bg=COLOR_AZUL_MARINO).pack(pady=(0, 14))
        for evento in ("<Button-1>", "<KeyPress>"):
            self.bind_all(evento, self._splash_saltar)
        self._splash_cuadro()

    def _splash_cuadro(self):
        sp = self._splash
        if sp is None or sp["terminado"]:
            return
        ruta = sp["archivos"][sp["indice"] % len(sp["archivos"])]
        try:
            with Image.open(ruta) as im:
                if im.size != sp["tam"]:
                    im = im.resize(sp["tam"], Image.BILINEAR)
                sp["actual"] = ImageTk.PhotoImage(im.copy())
            sp["label"].configure(image=sp["actual"])
        except OSError:
            pass
        sp["indice"] += 1
        if (datetime.now() - sp["inicio"]).total_seconds() * 1000 >= DURACION_SPLASH_MS:
            self._splash_terminar()
            return
        self.after(100, self._splash_cuadro)

    def _splash_saltar(self, evento=None):
        """Cierra la pantalla de carga antes de tiempo (clic o tecla, salvo teclas modificadoras)."""
        if evento is not None and getattr(evento, "keysym", "") in (
            "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock"
        ):
            return
        if self._splash is not None and not self._splash["terminado"]:
            self._splash_terminar()

    def _splash_terminar(self):
        if self._splash is None or self._splash["terminado"]:
            return
        self._splash["terminado"] = True
        for hijo in self.winfo_children():
            hijo.destroy()
        self.unbind_all("<Button-1>")
        self.unbind_all("<KeyPress>")
        self._splash = None
        self._crear_interfaz()

    # ---------- Interfaz principal ----------
    def _crear_interfaz(self):
        self.geometry("1150x780")
        self.minsize(900, 580)
        area = area_trabajo()
        if area:
            izq, arriba, der, abajo = area
            x = izq + max(0, (der - izq - 1150) // 2)
            y = arriba + max(0, (abajo - arriba - 780) // 2)
            self.geometry(f"+{x}+{y}")

        self.pegados = 0
        self.debug_visible = tk.BooleanVar(value=False)

        # Barra superior azul marino: gestión de la plantilla
        barra = tk.Frame(self, bg=COLOR_AZUL_MARINO, padx=16, pady=12)
        barra.pack(fill="x")
        tk.Label(barra, text="Plantilla SIDOC", font=(FUENTE, 10, "bold"), fg="#FFFFFF",
                 bg=COLOR_AZUL_MARINO).pack(side="left")
        self.lbl_plantilla = tk.Label(barra, text="(ninguna)", font=(FUENTE, 9), fg="#CBD5E1",
                                      bg=COLOR_AZUL_MARINO, anchor="w")
        self.lbl_plantilla.pack(side="left", padx=(12, 8), fill="x", expand=True)
        ttk.Button(barra, text="Cambiar plantilla...", style="BotonSecundarioClaro.TButton",
                   command=self.elegir_plantilla).pack(side="left", padx=4)
        ttk.Button(barra, text="Abrir carpeta de formatos", style="BotonSecundarioClaro.TButton",
                   command=self.abrir_formatos).pack(side="left", padx=4)
        ttk.Button(barra, text="? Modo Ayuda", style="BotonSecundarioClaro.TButton",
                   command=self.mostrar_ayuda).pack(side="right", padx=4)

        # Barra de acciones
        acciones = ttk.Frame(self, padding=(16, 12, 16, 4))
        acciones.pack(fill="x")
        ttk.Button(acciones, text="Cargar plano (Word)...", style="BotonSecundario.TButton",
                   command=self.cargar_planos).pack(side="left", padx=(0, 6))
        ttk.Button(acciones, text="Quitar planos", style="BotonPeligro.TButton",
                   command=self.limpiar).pack(side="left", padx=6)
        self.btn_generar = ttk.Button(acciones, text="Generar formato", style="BotonPrincipal.TButton",
                                      command=self.generar, state="disabled")
        self.btn_generar.pack(side="left", padx=6)
        ttk.Button(acciones, text="Abrir último reporte", style="BotonSecundario.TButton",
                   command=self.abrir_reporte).pack(side="right")

        # Tarjeta: texto pegado
        fila_texto = ttk.Frame(self, style="TFrame", padding=(16, 8, 16, 4))
        fila_texto.pack(fill="x")
        fila_texto.columnconfigure(0, weight=1)
        sombra_texto, cuerpo_texto = tarjeta(
            fila_texto,
            "O pegue aquí el contenido del plano (en vez del Word): una fila con columnas separadas por tab, o los 6 datos uno por línea",
        )
        sombra_texto.grid(row=0, column=0, sticky="nsew")
        cuerpo_texto.columnconfigure(0, weight=1)
        cuerpo_texto.rowconfigure(1, weight=1)
        self.txt_pegado = tk.Text(cuerpo_texto, height=6, font=("Consolas", 9), wrap="none",
                                  bg=COLOR_TARJETA, fg=COLOR_TEXTO, insertbackground=COLOR_AZUL_MARINO,
                                  relief="flat", highlightthickness=1, highlightbackground=COLOR_BORDE,
                                  highlightcolor=COLOR_AZUL)
        self.txt_pegado.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
        botones = ttk.Frame(cuerpo_texto, style="Tarjeta.TFrame")
        botones.grid(row=1, column=1, sticky="ns", padx=(8, 14), pady=(0, 12))
        ttk.Button(botones, text="Cargar texto pegado", style="BotonPrincipal.TButton",
                   command=self.cargar_texto).pack(fill="x")
        ttk.Button(botones, text="Borrar texto", style="BotonSecundario.TButton",
                   command=lambda: self.txt_pegado.delete("1.0", "end")).pack(fill="x", pady=6)

        # Tarjeta central: tabla de procesos
        sombra_tabla, cuerpo_tabla = tarjeta(self)
        sombra_tabla.pack(fill="both", expand=True, padx=16, pady=(8, 4))
        cuerpo_tabla.columnconfigure(0, weight=1)
        cuerpo_tabla.rowconfigure(1, weight=1)
        tk.Label(cuerpo_tabla, text="Procesos cargados (doble clic en un proceso generado para abrir su formato)",
                 font=(FUENTE, 9), fg=COLOR_TEXTO_SEC, bg=COLOR_TARJETA, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=14, pady=(12, 4))
        marco_tabla = tk.Frame(cuerpo_tabla, bg=COLOR_TARJETA)
        marco_tabla.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
        marco_tabla.columnconfigure(0, weight=1)
        marco_tabla.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(marco_tabla, columns=[c[0] for c in COLUMNAS], show="headings", height=8,
                                 style="Tablero.Treeview")
        for clave, titulo, ancho in COLUMNAS:
            self.tree.heading(clave, text=titulo)
            self.tree.column(clave, width=ancho, anchor="w" if clave == "nombre" else "center")
        self.tree.tag_configure("existe", foreground="#94A3B8")
        self.tree.bind("<Double-1>", self.abrir_formato)
        barra_y = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra_y.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        barra_y.grid(row=0, column=1, sticky="ns")

        # Tarjeta inferior: resultado / log
        sombra_res, cuerpo_res = tarjeta(self, "Resultado")
        sombra_res.pack(fill="x", padx=16, pady=(4, 12))
        cuerpo_res.columnconfigure(0, weight=1)
        cuerpo_res.rowconfigure(2, weight=1)
        cab = ttk.Frame(cuerpo_res, style="Tarjeta.TFrame", padding=(14, 8, 14, 4))
        cab.grid(row=1, column=0, sticky="ew")
        ttk.Label(cab, text="Detalle de la ejecución", style="Info.TLabel").pack(side="left")
        ttk.Checkbutton(cab, text="Mostrar debug", variable=self.debug_visible).pack(side="left", padx=14)
        ttk.Button(cab, text="Limpiar resultado", style="BotonSecundario.TButton",
                   command=self.limpiar_log).pack(side="right", padx=6)
        ttk.Button(cab, text="Abrir log de debug", style="BotonSecundario.TButton",
                   command=lambda: os.startfile(self.archivo_log)).pack(side="right")
        self.txt = tk.Text(cuerpo_res, height=8, font=("Consolas", 9), state="disabled", bg="#F8FAFC",
                           fg=COLOR_TEXTO, relief="flat", highlightthickness=1, highlightbackground=COLOR_BORDE,
                           highlightcolor=COLOR_AZUL, insertbackground=COLOR_AZUL_MARINO)
        self.txt.grid(row=2, column=0, sticky="nsew", padx=14, pady=(4, 14))

        self.archivo_log = configurar_debug("interfaz_SIDOC")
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
        archivo = getattr(self, "archivo_log", "logs/interfaz_sidoc.log")
        messagebox.showerror("Error inesperado", f"{valor}\n\nEl detalle quedó en:\n{archivo}")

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
        ruta = filedialog.askopenfilename(title="Seleccione la plantilla del formato", initialdir=sd.CARPETA,
                                          filetypes=[("Word", "*.docx")])
        if ruta:
            self.set_plantilla(ruta)

    def cargar_planos(self):
        rutas = filedialog.askopenfilenames(title="Seleccione el plano (Word)", initialdir=sd.CARPETA,
                                            filetypes=[("Word", "*.docx")])
        self.agregar(map(Path, rutas))

    def cargar_texto(self):
        texto = self.txt_pegado.get("1.0", "end").strip("\r\n")
        if not texto.strip():
            messagebox.showwarning("Sin texto", "Pegue primero el contenido del plano.")
            return
        self.pegados += 1
        nombre = f"Texto pegado {self.pegados}"
        copia = LOGS / f"{datetime.now():%Y%m%d-%H%M%S} SIDOC {nombre}.txt"
        copia.write_text(texto, encoding="utf-8")
        log_debug.info("Cargar texto: '%s' (%d caracteres). Copia del texto: %s", nombre, len(texto), copia)
        if self.agregar([sd.TextoPegado(texto, nombre)]):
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
                messagebox.showerror("Error al leer", f"No se pudo leer '{fuente.name}':\n{e}\n\n"
                                                      f"Detalle en: {self.archivo_log}")
                continue
            if not procesos:
                log_debug.warning("'%s' rechazado: 0 procesos", fuente.name)
                messagebox.showwarning("Sin procesos", f"No se encontraron procesos en '{fuente.name}'.\n\n"
                                       "Marque 'Mostrar debug' y vuelva a cargar para ver por qué se descartó "
                                       "cada fila.")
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
                self.tree.insert("", "end", tags=("existe",) if existe else (), values=(
                    p["proceso"], "Ya generado" if existe else "Nuevo", p["nombre"], p["cliente"],
                    p["comprador"], p["fecha_limite"]))
        self.btn_generar.configure(state="normal" if nuevos and self.plantilla else "disabled")

    def generar(self):
        self.configure(cursor="watch")
        self.log(f"--- {datetime.now():%m/%d/%Y %I:%M:%S %p} ---")
        try:
            log_debug.info("Generar formatos de %d fuente(s)", len(self.planos))
            reporte, self.ultimo_reporte = sd.procesar([p["ruta"] for p in self.planos], self.plantilla, log=self.log)
            log_debug.info("Resultado: generados=%s, omitidos=%s", [g["archivo"] for g in reporte["generados"]],
                           reporte["omitidos"])
        except Exception as e:
            log_debug.exception("Error al generar formatos")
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

    def mostrar_ayuda(self):
        """Muestra la ventana de ayuda modal."""
        ayuda_sidoc.mostrar_ayuda(self)


if __name__ == "__main__":
    App().mainloop()
