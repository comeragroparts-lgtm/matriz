"""Interfaz para cargar planos de Exiros (Word) y actualizar el Excel de control."""
import ctypes
import json
import logging
import os
import sys
import tkinter as tk
import traceback
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import openpyxl
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageGrab, ImageTk

from leer_planos import (CARPETA, HOJA, LOGS, REPORTES, SOLICITUDES, TextoPegado, buscar_excel, configurar_debug,
                         hoja_existente, leer_procesos, log_debug, procesar)

ICONO_APP = CARPETA / "multimedia" / "icono_exiros.ico"
CARPETA_SPLASH = CARPETA / "assets" / "images" / "pantalla_carga"
CARPETA_INSTRUCTIVO = CARPETA / "assets" / "images" / "instructivo exiros"
CONFIG_AYUDA = CARPETA / "apps" / "app_exiros" / "config_ayuda.json"
DURACION_SPLASH_MS = 60000  # máximo 1 minuto; cualquier clic o tecla la cierra antes
FUENTE = "Segoe UI"

PASOS_AYUDA = [
    {
        "titulo": "1. Ingreso al portal Exiros",
        "texto": (
            "Ingresa al portal Exiros mediante usuario y contraseña, los cuales "
            "se obtienen del cuadro de credenciales.\n\n"
            "Nota: Si no tienes acceso al cuadro de credenciales, valida directamente "
            "con Gestión TI."
        ),
        "imagen": "1. ingresa al portal exiros mediante usuario y contraseña la cual va a sacarce de el cuadro de credenciales nota si no tiene acceo al cuadro de credenciales validar con gestion ti.PNG",
        "objetivo": "lbl_excel",
        "etiqueta": "PASO 1 · INGRESO AL PORTAL",
        "apunta": "arriba",
    },
    {
        "titulo": "2. Identificación de nuevas solicitudes en Exiros",
        "texto": (
            "1. Ingresa a Bidding Point: en Supplier Workplace, despliega Biddings y haz clic en Bidding Point.\n"
            "2. En la pestaña Open verás el listado de licitaciones disponibles.\n"
            "3. Abre las solicitudes de hoy cuyo número esté en negrilla.\n"
            "4. También puedes validar por correo comparando el número de licitación.\n"
            "5. Haz clic sobre el número para abrir los detalles del requerimiento."
        ),
        "imagen": "2. punto dos validar block notas.png",
        "objetivo": "lbl_excel",
        "etiqueta": "PASO 2 · BUSCAR SOLICITUDES",
        "apunta": "arriba",
    },
    {
        "titulo": "3. Consulta de información y detalle de la solicitud",
        "texto": (
            "Una vez abierta la solicitud, identifica dos secciones clave:\n\n"
            "• Información general (arriba): N° de solicitud, nombre, comprador, fecha de inicio y cierre.\n"
            "• Detalle de los ítems (abajo): haz clic sobre cada ítem para desplegar cantidad, unidad, "
            "descripción detallada, referencia, fabricante e información técnica."
        ),
        "imagen": "3. punto tres validar block de notas.png",
        "objetivo": "lbl_excel",
        "etiqueta": "PASO 3 · DESPLEGAR ÍTEMS",
        "apunta": "arriba",
    },
    {
        "titulo": "4. Capturar y pegar el detalle de las referencias",
        "texto": (
            "1. Ubica en la solicitud el recuadro del listado de referencias.\n"
            "2. Toma una captura completa con Recortes (Win+Shift+S) y cópiala (Ctrl+C).\n"
            "3. En esta pantalla, ve a 'Imágenes para el Word' y pulsa 'Pegar imagen (Ctrl+V)'.\n"
            "   (Si hay varios ítems o páginas, repite la captura por cada cuadro)."
        ),
        "imagen": "4 imagen.jpg",
        "objetivo": "btn_pegar_img",
        "etiqueta": "PEGA LAS CAPTURAS AQUÍ",
        "apunta": "abajo",
    },
    {
        "titulo": "5. Copiar y pegar el texto de la solicitud",
        "texto": (
            "1. En la plataforma Exiros, selecciona y copia (Ctrl+C) todo el texto desde el nombre "
            "del proceso hasta la última referencia.\n"
            "2. Pega el contenido (Ctrl+V) en el cuadro blanco de la izquierda y haz clic en "
            "'Cargar texto pegado'.\n"
            "3. Verifica los datos organizados en la tabla inferior."
        ),
        "imagen": "5 imagen.jpg",
        "objetivo": "btn_cargar_texto",
        "etiqueta": "CARGA EL TEXTO AQUÍ",
        "apunta": "abajo",
    },
    {
        "titulo": "6. Actualizar, generar Excel y asignar el CRM",
        "texto": (
            "1. Haz clic en 'Actualizar Excel' para crear la hoja y generar el Word en EXIROS\\solicitudes.\n"
            "2. Cuando el estado cambie a 'Ya está en Excel', pulsa 'Abrir Excel' para verificar los datos.\n"
            "3. Redacta el correo al área comercial solicitando el CRM: incluye los datos principales, "
            "adjunta el Word generado y pega la tabla del Excel en el cuerpo del correo."
        ),
        "imagen": "6. imagen.jpg",
        "objetivo": "btn_actualizar",
        "etiqueta": "ACTUALIZA Y GENERA AQUÍ",
        "apunta": "arriba",
    },
]


def cargar_mostrar_ayuda_inicio() -> bool:
    """Lee si el recorrido de ayuda debe mostrarse automáticamente al iniciar (por defecto True)."""
    try:
        if CONFIG_AYUDA.exists():
            data = json.loads(CONFIG_AYUDA.read_text(encoding="utf-8"))
            return bool(data.get("mostrar_inicio", True))
    except (OSError, ValueError):
        pass
    return True


def guardar_mostrar_ayuda_inicio(valor: bool):
    """Guarda la preferencia de mostrar el recorrido de ayuda al iniciar."""
    try:
        CONFIG_AYUDA.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_AYUDA.write_text(json.dumps({"mostrar_inicio": bool(valor)}, indent=2), encoding="utf-8")
    except OSError:
        pass


def _fuente_sistema(tam: int, bold: bool = False):
    rutas = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for r in rutas:
        if os.path.exists(r):
            try:
                return ImageFont.truetype(r, tam)
            except OSError:
                pass
    return ImageFont.load_default()


def crear_indicador_3d_img(texto: str, apunta: str = "abajo", bg_fondo: str = "#F0F4F9") -> Image.Image:
    """Dibuja un badge 3D moderno con sombra, bisel brillante y dedito 3D señalando."""
    s = 2
    f_txt = _fuente_sistema(14 * s, bold=True)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bbox = tmp.textbbox((0, 0), texto, font=f_txt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    pad_x = 18 * s
    hand_area = 44 * s
    pill_w = hand_area + tw + pad_x * 2
    pill_h = 46 * s
    margen = 12 * s
    w = pill_w + margen * 2
    h = pill_h + margen * 2

    bg_hex = bg_fondo.lstrip("#")
    fondo_rgb = tuple(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))
    lienzo = Image.new("RGBA", (w, h), (*fondo_rgb, 255))

    sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sombra)
    sd.rounded_rectangle(
        [margen, margen + 5 * s, margen + pill_w, margen + pill_h + 5 * s],
        radius=23 * s,
        fill=(15, 23, 42, 110),
    )
    sombra = sombra.filter(ImageFilter.GaussianBlur(radius=5 * s))
    lienzo = Image.alpha_composite(lienzo, sombra)

    pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    grad = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    c_top, c_bot = (37, 99, 235), (29, 78, 216)
    for y in range(pill_h):
        t = y / max(pill_h - 1, 1)
        r = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
        g = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
        b = int(c_top[2] + (c_bot[2] - c_top[2]) * t)
        gd.line([(0, y), (pill_w, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (pill_w, pill_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=23 * s, fill=255)
    pill.paste(grad, (0, 0), mask)

    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle([1, 1, pill_w - 2, pill_h - 2], radius=23 * s, outline=(147, 197, 253, 210), width=2)
    pd.arc([4, 2, pill_w - 5, pill_h // 2], start=190, end=350, fill=(255, 255, 255, 110), width=2)

    hx = 18 * s
    hy = pill_h // 2
    pd.ellipse([hx - 10 * s, hy - 15 * s, hx + 20 * s, hy + 15 * s],
               fill=(250, 204, 21, 255), outline=(254, 240, 138, 255), width=2)
    pd.ellipse([hx - 6 * s, hy - 12 * s, hx + 8 * s, hy - 2 * s], fill=(254, 249, 195, 180))

    cx = hx + 5 * s
    if apunta == "arriba":
        pd.rounded_rectangle([cx - 6 * s, hy - 2 * s, cx + 6 * s, hy + 9 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
        pd.rounded_rectangle([cx - 3 * s, hy - 12 * s, cx + 3 * s, hy + 2 * s], radius=3 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
    else:
        pd.rounded_rectangle([cx - 6 * s, hy - 9 * s, cx + 6 * s, hy + 2 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)
        pd.rounded_rectangle([cx - 3 * s, hy - 2 * s, cx + 3 * s, hy + 12 * s], radius=3 * s,
                             fill=(255, 255, 255, 255), outline=(180, 83, 9, 255), width=2)

    tx = hand_area + pad_x // 2
    ty = (pill_h - th) // 2 - 2 * s
    pd.text((tx + 1, ty + 2), texto, font=f_txt, fill=(15, 23, 42, 120))
    pd.text((tx, ty), texto, font=f_txt, fill=(255, 255, 255, 255))

    lienzo.paste(pill, (margen, margen), pill)
    return lienzo.resize((w // s, h // s), Image.LANCZOS).convert("RGB")

# Identidad visual corporativa (Microsoft Fluent)
COLOR_FONDO = "#F0F4F9"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#E2E8F0"
COLOR_AZUL_MARINO = "#142C4C"
COLOR_AZUL = "#244D82"
COLOR_AZUL_ACERO = "#7593B7"
COLOR_TEXTO = "#1E293B"
COLOR_TEXTO_SEC = "#64748B"


def poner_icono(ventana):
    """Pone el icono propio de Exiros en la ventana y en la barra de tareas."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.exiros")
    except (OSError, AttributeError):
        pass
    try:
        ventana.iconbitmap(default=str(ICONO_APP))
    except tk.TclError:
        pass
    try:
        im = Image.open(ICONO_APP).resize((64, 64), Image.LANCZOS)
        ventana._app_icon = ImageTk.PhotoImage(im)
        ventana.iconphoto(True, ventana._app_icon)
    except (OSError, tk.TclError):
        pass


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
            tamanos = [(lado, lado), (lado * 2, lado * 2)]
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
    """Configura el tema visual (colores, tipografía, botones redondeados) sin tocar la lógica."""
    estilo = ttk.Style(app)
    estilo.theme_use("clam")
    app.configure(bg=COLOR_FONDO)
    estilo.configure(".", font=(FUENTE, 10), background=COLOR_FONDO, foreground=COLOR_TEXTO,
                     borderwidth=0, focuscolor=COLOR_BORDE)
    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("Tarjeta.TFrame", background=COLOR_TARJETA)
    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO)
    estilo.configure("Encabezado.TLabel", background=COLOR_AZUL_MARINO, foreground="#FFFFFF", font=(FUENTE, 10, "bold"))
    estilo.configure("Titulo.TLabel", background=COLOR_AZUL_MARINO, foreground="#FFFFFF", font=(FUENTE, 13, "bold"))
    estilo.configure("Subtitulo.TLabel", background=COLOR_AZUL_MARINO, foreground="#CBD5E1", font=(FUENTE, 9))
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
    """Tarjeta blanca con borde suave (efecto de tarjeta redondeada) y título opcional en la fila 0."""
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

COLUMNAS = [
    ("proceso", "No. proceso", 90), ("estado", "Estado", 110), ("num", "#", 35),
    ("descripcion", "Descripción", 300), ("cantidad", "Cantidad", 70), ("unidad", "Unidad", 100),
    ("compromiso", "Fecha compromiso", 115), ("marca", "Marca", 110), ("referencia", "Referencia", 110),
]


class App(tk.Tk):
    def __init__(self):
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.exiros")
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.title("Generador de descargas Exiros")
        poner_icono(self)
        estilo_tema(self)
        self.planos = []
        self.excel = None
        self.ultimo_reporte = None
        self._splash = None
        self._mostrar_splash()

    # ---------- Pantalla de carga (video) ----------
    def _mostrar_splash(self):
        carpetas = [CARPETA_SPLASH]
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
        logo = cargar_logo(ICONO_APP, 64) if ICONO_APP.exists() else None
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
        tk.Label(fondo, text="Generador de descargas Exiros", font=(FUENTE, 12, "bold"), fg="#FFFFFF",
                 bg=COLOR_AZUL_MARINO).pack(pady=(4, 2))
        tk.Label(fondo, text="AGROPARTS  ·  Pulse cualquier tecla o haga clic para continuar",
                 font=(FUENTE, 9), fg="#CBD5E1", bg=COLOR_AZUL_MARINO).pack(pady=(0, 14))
        for evento in ("<Button-1>", "<KeyPress>"):
            self.bind_all(evento, self._splash_saltar)
        self._splash_cuadro()

    def _splash_cuadro(self):
        s = self._splash
        if s is None or s["terminado"]:
            return
        ruta = s["archivos"][s["indice"] % len(s["archivos"])]
        try:
            with Image.open(ruta) as im:
                if im.size != s["tam"]:
                    im = im.resize(s["tam"], Image.BILINEAR)
                s["actual"] = ImageTk.PhotoImage(im.copy())
            s["label"].configure(image=s["actual"])
        except OSError:
            pass
        s["indice"] += 1
        if (datetime.now() - s["inicio"]).total_seconds() * 1000 >= DURACION_SPLASH_MS:
            self._splash_terminar()
            return
        self.after(100, self._splash_cuadro)

    def _splash_saltar(self, evento=None):
        """Cierra la pantalla de carga antes de tiempo (clic o tecla, salvo teclas modificadoras)."""
        if evento is not None and getattr(evento, "keysym", "") in ("Shift_L", "Shift_R", "Control_L", "Control_R",
                                                                     "Alt_L", "Alt_R", "Caps_Lock"):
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
        self.geometry("1150x830")
        self.minsize(900, 600)
        area = area_trabajo()
        if area:
            izq, arriba, der, abajo = area
            x = izq + max(0, (der - izq - 1150) // 2)
            y = arriba + max(0, (abajo - arriba - 830) // 2)
            self.geometry(f"+{x}+{y}")
        self.planos = []
        self.excel = None
        self.ultimo_reporte = None
        self.imagenes, self.miniaturas = [], []
        self.pegados = 0
        self.debug_visible = tk.BooleanVar(value=False)

        self._ayuda_activa = False
        self._ayuda_paso = 0
        self._ayuda_panel = None
        self._ayuda_indicador = None
        self._ayuda_borde = None
        self._ayuda_anim_job = None
        self._ayuda_anim_fase = 0
        self._ayuda_base_pos = (0, 0)
        self._ayuda_ind_img = None
        self.mostrar_ayuda_inicio = tk.BooleanVar(value=cargar_mostrar_ayuda_inicio())

        # Barra superior azul marino: gestión del Excel (ruta estándar fija)
        barra = tk.Frame(self, bg=COLOR_AZUL_MARINO, padx=16, pady=12)
        barra.pack(fill="x")
        tk.Label(barra, text="Excel de control", font=(FUENTE, 10, "bold"), fg="#FFFFFF",
                 bg=COLOR_AZUL_MARINO).pack(side="left")
        self.lbl_excel = tk.Label(barra, text="Estándar configurado", font=(FUENTE, 9), fg="#CBD5E1",
                                  bg=COLOR_AZUL_MARINO, anchor="w")
        self.lbl_excel.pack(side="left", padx=(12, 8), fill="x", expand=True)
        ttk.Button(barra, text="Cargar plantilla Excel...", style="BotonSecundarioClaro.TButton",
                   command=self.crear_excel_muestra).pack(side="left", padx=4)
        ttk.Button(barra, text="Abrir Excel", style="BotonSecundarioClaro.TButton",
                   command=self.abrir_excel).pack(side="left", padx=4)
        self.btn_ayuda = tk.Button(
            barra, text="?  Ayuda", font=(FUENTE, 9, "bold"), fg=COLOR_AZUL_MARINO, bg="#FFFFFF",
            activebackground="#DBEAFE", activeforeground=COLOR_AZUL_MARINO, relief="flat",
            cursor="hand2", padx=12, pady=6, command=self.alternar_ayuda,
        )
        self.btn_ayuda.pack(side="left", padx=(8, 0))

        acciones = ttk.Frame(self, padding=(16, 12, 16, 4))
        acciones.pack(fill="x")
        self.btn_cargar_word = ttk.Button(acciones, text="Cargar plano (Word)...", style="BotonSecundario.TButton",
                                          command=self.cargar_planos)
        self.btn_cargar_word.pack(side="left", padx=(0, 6))
        ttk.Button(acciones, text="Quitar planos", style="BotonPeligro.TButton",
                   command=self.limpiar).pack(side="left", padx=6)
        self.btn_actualizar = ttk.Button(acciones, text="Actualizar Excel", style="BotonPrincipal.TButton",
                                         command=self.actualizar, state="disabled")
        self.btn_actualizar.pack(side="left", padx=6)
        ttk.Button(acciones, text="Abrir Word de solicitudes", style="BotonSecundario.TButton",
                   command=self.abrir_solicitudes).pack(side="right", padx=(6, 0))
        ttk.Button(acciones, text="Abrir último reporte", style="BotonSecundario.TButton",
                   command=self.abrir_reporte).pack(side="right")

        # Dos tarjetas horizontales: texto pegado e imágenes
        fila = ttk.Frame(self, style="TFrame", padding=(16, 8, 16, 4))
        fila.pack(fill="x")
        fila.columnconfigure(0, weight=3)
        fila.columnconfigure(1, weight=2)

        sombra_texto, cuerpo_texto = tarjeta(fila, "Pegue aquí el contenido del plano (en vez del Word) o filas copiadas del Excel")
        sombra_texto.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        cuerpo_texto.columnconfigure(0, weight=1)
        cuerpo_texto.rowconfigure(1, weight=1)
        self.txt_pegado = tk.Text(cuerpo_texto, height=7, font=("Consolas", 9), wrap="none",
                                  bg=COLOR_TARJETA, fg=COLOR_TEXTO, insertbackground=COLOR_AZUL_MARINO,
                                  relief="flat", highlightthickness=1, highlightbackground=COLOR_BORDE,
                                  highlightcolor=COLOR_AZUL)
        self.txt_pegado.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
        botones = ttk.Frame(cuerpo_texto, style="Tarjeta.TFrame")
        botones.grid(row=1, column=1, sticky="ns", padx=(8, 14), pady=(0, 12))
        self.btn_cargar_texto = ttk.Button(botones, text="Cargar texto pegado", style="BotonPrincipal.TButton",
                                           command=self.cargar_texto)
        self.btn_cargar_texto.pack(fill="x")
        ttk.Button(botones, text="Borrar texto", style="BotonSecundario.TButton",
                   command=lambda: self.txt_pegado.delete("1.0", "end")).pack(fill="x", pady=6)

        sombra_img, cuerpo_img = tarjeta(fila, "Imágenes para el Word de la solicitud (van debajo de los textos)")
        sombra_img.grid(row=0, column=1, sticky="nsew")
        cuerpo_img.columnconfigure(0, weight=1)
        cuerpo_img.rowconfigure(1, weight=1)
        botones_img = ttk.Frame(cuerpo_img, style="Tarjeta.TFrame")
        botones_img.grid(row=1, column=1, sticky="ns", padx=(8, 14), pady=14)
        self.btn_pegar_img = ttk.Button(botones_img, text="Pegar imagen (Ctrl+V)", style="BotonPrincipal.TButton",
                                        command=self.pegar_imagen)
        self.btn_pegar_img.pack(fill="x")
        ttk.Button(botones_img, text="Agregar desde archivo...", style="BotonSecundario.TButton",
                   command=self.imagen_desde_archivo).pack(fill="x", pady=6)
        ttk.Button(botones_img, text="Quitar imágenes", style="BotonPeligro.TButton",
                   command=self.quitar_imagenes).pack(fill="x")
        self.marco_miniaturas = tk.Frame(cuerpo_img, bg=COLOR_TARJETA)
        self.marco_miniaturas.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.lbl_sin_img = tk.Label(self.marco_miniaturas, bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC, justify="left",
                                    font=(FUENTE, 9), text=(
                                        "Copie una imagen (recorte de pantalla, Ctrl+C) y pulse "
                                        "'Pegar imagen' o Ctrl+V fuera del cuadro de texto."))
        self.lbl_sin_img.pack(padx=6, pady=20, anchor="w")
        self.bind_all("<Control-v>", self.pegar_imagen_atajo, add="+")
        self.bind_all("<Control-V>", self.pegar_imagen_atajo, add="+")

        # Tarjeta central: tabla de ítems
        sombra_tabla, cuerpo_tabla = tarjeta(self)
        sombra_tabla.pack(fill="both", expand=True, padx=16, pady=(8, 4))
        cuerpo_tabla.columnconfigure(0, weight=1)
        cuerpo_tabla.rowconfigure(1, weight=1)
        self.lbl_info = tk.Label(cuerpo_tabla, text="Cargue un plano para ver su contenido.", font=(FUENTE, 9),
                                 fg=COLOR_TEXTO_SEC, bg=COLOR_TARJETA, anchor="w")
        self.lbl_info.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 4))
        marco_tabla = tk.Frame(cuerpo_tabla, bg=COLOR_TARJETA)
        marco_tabla.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
        marco_tabla.columnconfigure(0, weight=1)
        marco_tabla.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(marco_tabla, columns=[c[0] for c in COLUMNAS], show="headings", height=10,
                                 style="Tablero.Treeview")
        for clave, titulo, ancho in COLUMNAS:
            self.tree.heading(clave, text=titulo)
            self.tree.column(clave, width=ancho, anchor="w" if clave == "descripcion" else "center")
        self.tree.tag_configure("existe", foreground="#94A3B8")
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
                   command=self.abrir_log).pack(side="right")
        self.txt = tk.Text(cuerpo_res, height=9, font=("Consolas", 9), state="disabled", bg="#F8FAFC",
                           fg=COLOR_TEXTO, relief="flat", highlightthickness=1, highlightbackground=COLOR_BORDE,
                           highlightcolor=COLOR_AZUL, insertbackground=COLOR_AZUL_MARINO)
        self.txt.grid(row=2, column=0, sticky="nsew", padx=14, pady=(4, 14))

        self.archivo_log = configurar_debug("interfaz")
        log_debug.addHandler(HandlerTexto(self))
        log_debug.info("=== Interfaz iniciada ===")

        try:
            self.set_excel(buscar_excel())
        except ValueError as e:
            log_debug.warning("No se encontró el Excel automáticamente: %s", e)
            self.log(str(e))

        self.bind("<Escape>", lambda _e: self.cerrar_ayuda() if self._ayuda_activa else None)
        self.bind("<Right>", lambda _e: self._mover_ayuda(1) if self._ayuda_activa else None)
        self.bind("<Left>", lambda _e: self._mover_ayuda(-1) if self._ayuda_activa else None)
        if self.mostrar_ayuda_inicio.get():
            self.after(50, self.iniciar_ayuda)

    # ---------- Recorrido de Ayuda 3D ----------
    def alternar_ayuda(self):
        if self._ayuda_activa:
            self.cerrar_ayuda()
        else:
            self.iniciar_ayuda()

    def iniciar_ayuda(self):
        self._ayuda_activa = True
        self._ayuda_paso = 0
        self.btn_ayuda.configure(text="✖  Cerrar Ayuda", bg="#FEF08A", fg="#713F12")
        self._mostrar_paso_ayuda()

    def cerrar_ayuda(self):
        self._ayuda_activa = False
        if self._ayuda_anim_job is not None:
            self.after_cancel(self._ayuda_anim_job)
            self._ayuda_anim_job = None
        self.btn_ayuda.configure(text="?  Ayuda", bg="#FFFFFF", fg=COLOR_AZUL_MARINO)
        for widget in (self._ayuda_panel, self._ayuda_indicador, self._ayuda_borde):
            if widget is not None:
                widget.destroy()
        self._ayuda_panel = None
        self._ayuda_indicador = None
        self._ayuda_borde = None
        self._ayuda_ind_img = None

    def _mover_ayuda(self, delta: int):
        nuevo = self._ayuda_paso + delta
        if 0 <= nuevo < len(PASOS_AYUDA):
            self._ayuda_paso = nuevo
            self._mostrar_paso_ayuda()
        elif nuevo >= len(PASOS_AYUDA):
            self.cerrar_ayuda()

    def _al_cambiar_check_ayuda(self):
        guardar_mostrar_ayuda_inicio(self.mostrar_ayuda_inicio.get())

    def _animar_indicador(self):
        if not self._ayuda_activa or self._ayuda_indicador is None or not self._ayuda_indicador.winfo_exists():
            return
        self._ayuda_anim_fase = (self._ayuda_anim_fase + 1) % 6
        offset_y = (0, -2, -4, -5, -4, -2)[self._ayuda_anim_fase]
        bx, by = self._ayuda_base_pos
        self._ayuda_indicador.place(x=bx, y=by + offset_y)
        self._ayuda_anim_job = self.after(110, self._animar_indicador)

    def _widget_objetivo(self, clave: str):
        return {
            "lbl_excel": self.lbl_excel,
            "btn_cargar_word": self.btn_cargar_word,
            "btn_cargar_texto": self.btn_cargar_texto,
            "btn_pegar_img": self.btn_pegar_img,
            "tree": self.tree,
            "btn_actualizar": self.btn_actualizar,
            "btn_ayuda": self.btn_ayuda,
        }.get(clave)

    def _ruta_imagen_instructivo(self, nombre_archivo: str) -> Path | None:
        candidatos = [CARPETA_INSTRUCTIVO / nombre_archivo]
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            candidatos.append(Path(sys._MEIPASS) / "multimedia" / "instructivo exiros" / nombre_archivo)
        return next((p for p in candidatos if p.exists()), None)

    def _ampliar_imagen_instructivo(self, ruta: Path, titulo: str):
        visor = tk.Toplevel(self)
        visor.title(titulo)
        visor.configure(bg="#0F172A")
        area = area_trabajo() or (0, 0, self.winfo_screenwidth(), self.winfo_screenheight())
        max_w = max(640, int((area[2] - area[0]) * 0.85))
        max_h = max(480, int((area[3] - area[1]) * 0.85))
        try:
            with Image.open(ruta) as im:
                im_copia = im.convert("RGB")
                im_copia.thumbnail((max_w, max_h), Image.LANCZOS)
                foto = ImageTk.PhotoImage(im_copia)
        except OSError:
            visor.destroy()
            return
        visor._foto_grande = foto
        tk.Label(visor, image=foto, bg="#0F172A", bd=0).pack(padx=12, pady=12)
        tk.Label(visor, text="Haz clic o pulsa Esc para cerrar la vista ampliada",
                 font=(FUENTE, 9), fg="#CBD5E1", bg="#0F172A").pack(pady=(0, 10))
        visor.bind("<Button-1>", lambda _e: visor.destroy())
        visor.bind("<Escape>", lambda _e: visor.destroy())

    def _mostrar_paso_ayuda(self):
        if not self._ayuda_activa:
            return
        self.update_idletasks()
        paso = PASOS_AYUDA[self._ayuda_paso]
        total = len(PASOS_AYUDA)

        if self._ayuda_anim_job is not None:
            self.after_cancel(self._ayuda_anim_job)
            self._ayuda_anim_job = None

        for widget in (self._ayuda_panel, self._ayuda_indicador, self._ayuda_borde):
            if widget is not None:
                widget.destroy()

        win_w = max(self.winfo_width(), 900)
        win_h = max(self.winfo_height(), 600)

        target = self._widget_objetivo(paso["objetivo"])
        if target is not None and target.winfo_exists():
            tx = target.winfo_rootx() - self.winfo_rootx()
            ty = target.winfo_rooty() - self.winfo_rooty()
            tw = target.winfo_width()
            th = target.winfo_height()

            self._ayuda_borde = tk.Frame(self, bg="#2563EB")
            self._ayuda_borde.place(x=max(0, tx - 3), y=max(0, ty - 3), width=tw + 6, height=4)

            if paso["objetivo"] in ("lbl_excel", "btn_ayuda"):
                bg_ind = COLOR_AZUL_MARINO
            elif paso["objetivo"] in ("btn_pegar_img", "btn_cargar_texto"):
                bg_ind = COLOR_TARJETA
            else:
                bg_ind = COLOR_FONDO
            ind_pil = crear_indicador_3d_img(paso["etiqueta"], apunta=paso["apunta"], bg_fondo=bg_ind)
            self._ayuda_ind_img = ImageTk.PhotoImage(ind_pil)
            self._ayuda_indicador = tk.Label(
                self, image=self._ayuda_ind_img, bg=bg_ind, bd=0, highlightthickness=0
            )
            ind_x = max(12, min(tx + 4, win_w - ind_pil.width - 12))
            if paso["apunta"] == "arriba":
                ind_y = ty + th + 4
            else:
                ind_y = max(60, ty - ind_pil.height - 2)
            self._ayuda_base_pos = (ind_x, ind_y)
            self._ayuda_anim_fase = 0
            self._ayuda_indicador.place(x=ind_x, y=ind_y)
            self._ayuda_indicador.lift()
            self._animar_indicador()

        borde_panel = tk.Frame(self, bg="#1D4ED8", padx=2, pady=2)
        self._ayuda_panel = borde_panel
        tk.Frame(borde_panel, bg="#3B82F6", height=4).pack(fill="x")
        panel = tk.Frame(borde_panel, bg="#FFFFFF", padx=20, pady=14)
        panel.pack(fill="both", expand=True)

        top = tk.Frame(panel, bg="#FFFFFF")
        top.pack(fill="x", pady=(0, 6))
        tk.Label(
            top, text=f"INSTRUCTIVO EXIROS · PASO {self._ayuda_paso + 1} DE {total}",
            font=(FUENTE, 9, "bold"), fg="#1D4ED8", bg="#EFF6FF", padx=10, pady=4,
        ).pack(side="left")
        puntos = "  ".join("●" if i == self._ayuda_paso else "○" for i in range(total))
        tk.Label(top, text=puntos, font=(FUENTE, 10), fg="#2563EB", bg="#FFFFFF").pack(side="left", padx=10)
        tk.Button(
            top, text="✖", font=(FUENTE, 10, "bold"), fg="#64748B", bg="#FFFFFF",
            activebackground="#F1F5F9", relief="flat", cursor="hand2", command=self.cerrar_ayuda,
        ).pack(side="right")

        tk.Label(panel, text=paso["titulo"], font=(FUENTE, 13, "bold"), fg="#0F172A",
                 bg="#FFFFFF", anchor="w").pack(fill="x", pady=(2, 6))

        # Contenido: texto del instructivo + imagen ilustrativa del paso
        cuerpo = tk.Frame(panel, bg="#FFFFFF")
        cuerpo.pack(fill="x", pady=(0, 8))

        ruta_img = self._ruta_imagen_instructivo(paso.get("imagen", ""))
        self._ayuda_paso_img = None
        if ruta_img is not None:
            try:
                with Image.open(ruta_img) as im:
                    im_rgb = im.convert("RGB")
                    im_rgb.thumbnail((250, 175), Image.LANCZOS)
                    self._ayuda_paso_img = ImageTk.PhotoImage(im_rgb)
                marco_img = tk.Frame(cuerpo, bg="#E2E8F0", padx=1, pady=1)
                marco_img.pack(side="right", padx=(14, 0), anchor="n")
                lbl_img = tk.Label(marco_img, image=self._ayuda_paso_img, bg="#FFFFFF", cursor="hand2")
                lbl_img.pack()
                lbl_img.bind("<Button-1>", lambda _e, r=ruta_img, t=paso["titulo"]: self._ampliar_imagen_instructivo(r, t))
                tk.Label(marco_img, text="🔍 Clic para ampliar imagen", font=(FUENTE, 8),
                         fg="#1D4ED8", bg="#EFF6FF", pady=3, cursor="hand2").pack(fill="x")
            except OSError:
                pass

        tk.Label(cuerpo, text=paso["texto"], font=(FUENTE, 9), fg="#334155", bg="#FFFFFF",
                 justify="left", wraplength=390 if self._ayuda_paso_img else 620,
                 anchor="nw").pack(side="left", fill="both", expand=True)

        tk.Checkbutton(
            panel, text="Mostrar esta guía automáticamente al iniciar",
            variable=self.mostrar_ayuda_inicio, command=self._al_cambiar_check_ayuda,
            font=(FUENTE, 9), fg="#475569", bg="#FFFFFF", activebackground="#FFFFFF",
            selectcolor="#FFFFFF", cursor="hand2", anchor="w",
        ).pack(fill="x", pady=(2, 10))

        nav = tk.Frame(panel, bg="#FFFFFF")
        nav.pack(fill="x")
        if self._ayuda_paso > 0:
            tk.Button(
                nav, text="← Anterior", font=(FUENTE, 9, "bold"), fg="#1D4ED8", bg="#EFF6FF",
                activebackground="#DBEAFE", relief="flat", cursor="hand2", padx=14, pady=7,
                command=lambda: self._mover_ayuda(-1),
            ).pack(side="left")

        tk.Button(
            nav, text="Desactivar guía", font=(FUENTE, 9), fg="#64748B", bg="#F1F5F9",
            activebackground="#E2E8F0", relief="flat", cursor="hand2", padx=12, pady=7,
            command=lambda: (self.mostrar_ayuda_inicio.set(False), self._al_cambiar_check_ayuda(), self.cerrar_ayuda()),
        ).pack(side="left", padx=8 if self._ayuda_paso > 0 else 0)

        es_ultimo = self._ayuda_paso == total - 1
        tk.Button(
            nav, text="Finalizar ✔" if es_ultimo else "Siguiente →",
            font=(FUENTE, 9, "bold"), fg="#FFFFFF",
            bg="#15803D" if es_ultimo else "#1D4ED8",
            activebackground="#166534" if es_ultimo else "#1E40AF",
            activeforeground="#FFFFFF", relief="flat", cursor="hand2", padx=16, pady=7,
            command=lambda: self._mover_ayuda(1),
        ).pack(side="right")

        panel_w = 690
        panel_x = max(20, (win_w - panel_w) // 2)
        if paso["objetivo"] in ("lbl_excel", "btn_actualizar", "btn_ayuda"):
            panel_y = max(130, int(win_h * 0.30))
        elif paso["objetivo"] in ("btn_pegar_img", "btn_cargar_texto"):
            panel_y = max(120, int(win_h * 0.42))
        else:
            panel_y = 120

        borde_panel.place(x=panel_x, y=panel_y, width=panel_w)
        borde_panel.lift()

    def report_callback_exception(self, tipo, valor, tb):
        detalle = "".join(traceback.format_exception(tipo, valor, tb))
        log_debug.error("Error inesperado en la interfaz:\n%s", detalle)
        messagebox.showerror("Error inesperado", f"{valor}\n\nEl detalle quedó en:\n{self.archivo_log}")

    def pegar_imagen_atajo(self, _evento=None):
        """Ctrl+V: si en el portapapeles hay una imagen, la agrega (en el cuadro de texto sigue pegando texto)."""
        if isinstance(ImageGrab.grabclipboard(), (Image.Image, list)):
            self.pegar_imagen(silencioso=True)

    def pegar_imagen(self, silencioso=False):
        contenido = ImageGrab.grabclipboard()
        if isinstance(contenido, Image.Image):
            self.agregar_imagen(contenido)
        elif isinstance(contenido, list):
            archivos = [f for f in contenido if Path(f).suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp", ".gif")]
            for f in archivos:
                self.agregar_imagen(Image.open(f))
            if not archivos and not silencioso:
                messagebox.showwarning("Sin imagen", "Los archivos copiados no son imágenes.")
        elif not silencioso:
            messagebox.showwarning("Sin imagen", "No hay ninguna imagen copiada en el portapapeles.\n\n"
                                   "Haga un recorte (Win+Shift+S) o copie una imagen y vuelva a intentar.")

    def imagen_desde_archivo(self):
        for ruta in filedialog.askopenfilenames(title="Seleccione imágenes", initialdir=CARPETA,
                                                filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.gif")]):
            self.agregar_imagen(Image.open(ruta))

    def agregar_imagen(self, imagen):
        carpeta = LOGS / "imagenes"
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta = carpeta / f"{datetime.now():%Y%m%d-%H%M%S-%f}.png"
        imagen.convert("RGB").save(ruta)
        self.imagenes.append(ruta)
        log_debug.info("Imagen agregada: %s (%dx%d px)", ruta, *imagen.size)
        self.lbl_sin_img.pack_forget()
        miniatura = imagen.copy()
        miniatura.thumbnail((160, 90))
        foto = ImageTk.PhotoImage(miniatura)
        self.miniaturas.append(foto)
        tk.Label(self.marco_miniaturas, image=foto, bg=COLOR_TARJETA, relief="solid", bd=1).pack(
            side="left", padx=4, pady=3)
        self.refrescar_tabla()

    def quitar_imagenes(self):
        self.imagenes.clear()
        self.miniaturas.clear()
        for w in self.marco_miniaturas.winfo_children():
            if w is not self.lbl_sin_img:
                w.destroy()
        self.lbl_sin_img.pack(padx=8, pady=30)
        self.refrescar_tabla()

    def abrir_solicitudes(self):
        SOLICITUDES.mkdir(exist_ok=True)
        os.startfile(SOLICITUDES)

    def abrir_log(self):
        os.startfile(self.archivo_log)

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

    def set_excel(self, ruta):
        self.excel = Path(ruta)
        self.lbl_excel.configure(text=f"{self.excel.name} (estándar)")
        self.refrescar_tabla()

    def elegir_excel(self):
        ruta = filedialog.askopenfilename(title="Seleccione el Excel de control", initialdir=CARPETA,
                                          filetypes=[("Excel", "*.xlsx")])
        if not ruta:
            return
        if HOJA not in openpyxl.load_workbook(ruta, read_only=True).sheetnames:
            messagebox.showerror("Excel no válido", f"El archivo no tiene la hoja '{HOJA}'.")
            return
        self.set_excel(ruta)

    def cargar_planos(self):
        rutas = filedialog.askopenfilenames(title="Seleccione el plano (Word)", initialdir=CARPETA,
                                            filetypes=[("Word", "*.docx")])
        self.agregar([Path(r) for r in rutas])

    def cargar_texto(self):
        texto = self.txt_pegado.get("1.0", "end").strip("\r\n")
        if not texto.strip():
            messagebox.showwarning("Sin texto", "Pegue primero el contenido del plano.")
            return
        self.pegados += 1
        nombre = f"Texto pegado {self.pegados}"
        copia = LOGS / f"{datetime.now():%Y%m%d-%H%M%S} {nombre}.txt"
        copia.write_text(texto, encoding="utf-8")
        log_debug.info("Cargar texto: '%s' (%d caracteres). Copia del texto: %s", nombre, len(texto), copia)
        if self.agregar([TextoPegado(texto, nombre)]):
            self.txt_pegado.delete("1.0", "end")

    def agregar(self, fuentes):
        agregados = 0
        for fuente in fuentes:
            if any(p["ruta"] == fuente for p in self.planos):
                continue
            log_debug.info("Leyendo '%s'", fuente.name)
            try:
                procesos = leer_procesos(fuente)
            except Exception as e:
                log_debug.exception("Error leyendo '%s'", fuente.name)
                messagebox.showerror("Error al leer", f"No se pudo leer '{fuente.name}':\n{e}\n\n"
                                                      f"Detalle en: {self.archivo_log}")
                continue
            if not any(items for _, items in procesos):
                log_debug.warning("'%s' rechazado: 0 ítems. Active 'Mostrar debug' para ver cada línea descartada",
                                  fuente.name)
                messagebox.showwarning("Sin ítems", (
                    f"No se encontraron ítems en '{fuente.name}'.\n\nPegue el contenido del plano de Exiros "
                    "o filas copiadas del Excel de control (columnas A a AA).\n\n"
                    "Marque 'Mostrar debug' y vuelva a cargar para ver por qué se descartó cada línea."))
                continue
            if not all(enc["licitacion"] for enc, _ in procesos):
                log_debug.warning("'%s' rechazado: sin número de licitación", fuente.name)
                messagebox.showwarning("Sin número de proceso", f"No se encontró el número (N° ...) en '{fuente.name}'.")
                continue
            log_debug.info("'%s' cargado: %s", fuente.name,
                           [(enc["licitacion"], len(items)) for enc, items in procesos])
            for encabezado, items in procesos:
                self.planos.append({"ruta": fuente, "encabezado": encabezado, "items": items})
            agregados += 1
        self.refrescar_tabla()
        return agregados

    def limpiar(self):
        self.planos.clear()
        self.refrescar_tabla()

    def refrescar_tabla(self):
        self.tree.delete(*self.tree.get_children())
        wb = openpyxl.load_workbook(self.excel) if self.excel and self.planos else None
        if wb:
            log_debug.debug("Tabla: Excel '%s' con hojas %s", self.excel.name, wb.sheetnames)
        nuevos = 0
        for plano in self.planos:
            enc = plano["encabezado"]
            existe = wb is not None and hoja_existente(wb, enc["licitacion"]) is not None
            nuevos += not existe
            for it in plano["items"]:
                fecha = it["compromiso"]
                self.tree.insert("", "end", tags=("existe",) if existe else (), values=(
                    enc["licitacion"], "Ya está en Excel" if existe else "Nuevo", it["numero"],
                    it["descripcion_corta"], it["cantidad"], it["unidad"] or "",
                    fecha.strftime("%m/%d/%Y") if isinstance(fecha, datetime) else fecha or "",
                    it["marca"] or "", it["referencia"] or ""))
        if self.planos:
            e = self.planos[-1]["encabezado"]
            self.lbl_info.configure(text=(
                f"Proceso {e['licitacion']} – {e['nombre']}   |   Comprador: {e['comprador']}   |   "
                f"Cierre: {e['fecha_cierre']} {e['hora_cierre']}   |   Planos cargados: {len(self.planos)}"))
        else:
            self.lbl_info.configure(text="Cargue un plano para ver su contenido.")
        listo = (nuevos or (self.imagenes and self.planos)) and self.excel
        self.btn_actualizar.configure(state="normal" if listo else "disabled")

    def actualizar(self):
        self.configure(cursor="watch")
        self.log(f"--- {datetime.now():%m/%d/%Y %I:%M:%S %p} ---")
        try:
            fuentes = list(dict.fromkeys(p["ruta"] for p in self.planos))
            log_debug.info("Actualizar Excel con %d fuente(s)", len(fuentes))
            log_debug.info("Imágenes para el Word: %s", [str(i) for i in self.imagenes])
            reporte, self.ultimo_reporte = procesar(fuentes, self.excel, log=self.log, imagenes=self.imagenes)
            log_debug.info("Resultado: estado=%s, hojas=%s, agregados=%d, omitidos=%d", reporte["estado"],
                           reporte["hojas_creadas"], reporte["total_agregados"], reporte["total_omitidos"])
        except Exception as e:
            log_debug.exception("Error al actualizar el Excel")
            messagebox.showerror("Error", f"{e}\n\nDetalle en: {self.archivo_log}")
            return
        finally:
            self.configure(cursor="")
        if reporte["estado"].startswith("error"):
            messagebox.showwarning("No se guardó", f"Cierre '{self.excel.name}' en Excel y vuelva a intentar.")
        elif reporte["hojas_creadas"] or reporte["words_generados"]:
            messagebox.showinfo("Excel actualizado", (
                f"Se crearon {len(reporte['hojas_creadas'])} hoja(s): {', '.join(reporte['hojas_creadas'])}\n"
                f"Filas agregadas: {reporte['total_agregados']}\n"
                f"Word generados / actualizados: {', '.join(reporte['words_generados']) or 'ninguno'}\n"
                f"Imágenes puestas en el Word: {reporte['imagenes']}"))
        if reporte["words_generados"]:
            self.quitar_imagenes()
        self.refrescar_tabla()

    def abrir_excel(self):
        if self.excel:
            os.startfile(self.excel)

    def crear_excel_muestra(self):
        """Permite cargar una plantilla Excel desde cualquier ubicación."""
        try:
            # Verificar si ya existe un Excel
            try:
                excel_existente = buscar_excel()
                respuesta = messagebox.askyesno(
                    "Excel ya existe",
                    f"Ya existe un Excel de control:\n{excel_existente.name}\n\n"
                    "¿Deseas cargar otro de todas formas?\n"
                    "(El existente NO se borrará)"
                )
                if not respuesta:
                    return
            except ValueError:
                pass  # No existe Excel, continuar
            
            # Abrir diálogo para seleccionar plantilla
            archivo_plantilla = filedialog.askopenfilename(
                title="Selecciona la plantilla Excel de EXIROS",
                filetypes=[
                    ("Archivos Excel", "*.xlsx *.xls"),
                    ("Todos los archivos", "*.*")
                ],
                initialdir=str(Path.home() / "Downloads")
            )
            
            if not archivo_plantilla:
                return  # Usuario canceló
            
            plantilla_path = Path(archivo_plantilla)
            
            # Verificar que tenga la hoja requerida
            try:
                wb_test = openpyxl.load_workbook(plantilla_path, read_only=True)
                if HOJA not in wb_test.sheetnames:
                    messagebox.showerror(
                        "Excel inválido",
                        f"El archivo seleccionado no tiene la hoja requerida:\n'{HOJA}'\n\n"
                        f"Hojas encontradas: {', '.join(wb_test.sheetnames)}"
                    )
                    return
                wb_test.close()
            except Exception as e:
                messagebox.showerror(
                    "Error al leer Excel",
                    f"No se pudo leer el archivo:\n{e}"
                )
                return
            
            # Crear nombre único si ya existe
            contador = 1
            destino = CARPETA / "EXIROS.xlsx"
            while destino.exists():
                destino = CARPETA / f"EXIROS ({contador}).xlsx"
                contador += 1
            
            # Copiar archivo
            shutil.copy(plantilla_path, destino)
            self.set_excel(destino)
            
            messagebox.showinfo(
                "Excel cargado",
                f"✅ Excel cargado exitosamente:\n{destino.name}\n\n"
                "Ahora puedes cargar planos y actualizar el Excel."
            )
            self.log(f"✅ Excel cargado desde: {plantilla_path.name} → {destino.name}")
            log_debug.info(f"Excel cargado: {destino}")
            
        except Exception as e:
            log_debug.exception("Error al cargar Excel")
            messagebox.showerror("Error", f"No se pudo cargar el Excel:\n{e}")

    def abrir_reporte(self):
        reporte = self.ultimo_reporte or max(REPORTES.glob("*.json"), default=None, key=os.path.getmtime)
        if reporte:
            os.startfile(reporte)
        else:
            messagebox.showinfo("Sin reportes", "Todavía no hay reportes.")


if __name__ == "__main__":
    App().mainloop()
