"""Guía interactiva paso a paso para Descarga Riopaila basada en el manual oficial."""
import json
import os
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageTk

BASE_DIR = Path(__file__).resolve().parent
CARPETA_INSTRUCTIVO = BASE_DIR / "assets" / "instructivo"
CONFIG_AYUDA = BASE_DIR / "descargas" / "config_ayuda_riopaila.json"

PASOS_RIOPAILA = [
    {
        "titulo": "1. Configuración de credenciales",
        "texto": (
            "Antes de iniciar, diligencia el cuadro de credenciales con los datos asignados:\n\n"
            "• Credenciales Riopaila: Usuario y Contraseña.\n"
            "• Credenciales Siesa CRM: Usuario, Contraseña, Secret ID y API key."
        ),
        "imagen": "paso_1.png",
        "objetivo": "frame_creds",
        "etiqueta": "PASO 1 · DILIGENCIA CREDENCIALES",
        "apunta": "arriba",
    },
    {
        "titulo": "2. Obtención del número de proceso",
        "texto": (
            "1. Ingresa al correo en Outlook.\n"
            "2. Ubica el mensaje de invitación enviado por Riopaila Castilla.\n"
            "3. Identifica el 'Código del proceso' en el asunto o cuerpo (ej: 2026-23311).\n"
            "4. Cópialo con Ctrl + C."
        ),
        "imagen": "paso_2.png",
        "objetivo": "frame_procesos",
        "etiqueta": "PASO 2 · COPIA EL CÓDIGO DEL CORREO",
        "apunta": "arriba",
    },
    {
        "titulo": "3. Pegar los procesos en la columna izquierda",
        "texto": (
            "1. En 'Números de proceso a exportar', pega el número con Ctrl + V en la fila 1.\n"
            "2. Tienes 5 filas iniciales; si necesitas más o menos, usa el selector 'Filas:' "
            "o los botones '➕ Agregar' (azul) y '➖ Eliminar' (rojo)."
        ),
        "imagen": "paso_2.png",
        "objetivo": "frame_procesos",
        "etiqueta": "PASO 3 · INGRESA LOS PROCESOS AQUÍ",
        "apunta": "arriba",
    },
    {
        "titulo": "4. Exportar a Excel",
        "texto": (
            "1. Verifica los números de proceso ingresados.\n"
            "2. Haz clic en el botón azul '⬇ Exportar a Excel' en la parte inferior.\n"
            "3. El archivo Procesos_Proveedor.xlsx se descargará automáticamente."
        ),
        "imagen": "paso_3.png",
        "objetivo": "btn_exportar",
        "etiqueta": "PASO 4 · EXPORTAR A EXCEL",
        "apunta": "abajo",
    },
    {
        "titulo": "5. Seguimiento en 'Log Riopaila'",
        "texto": (
            "• Durante la descarga, el botón cambiará a '⏳ Procesando...'.\n"
            "• En el panel derecho '📋 Log Riopaila' verás en tiempo real el inicio de Chrome, "
            "login y extracción de ítems, junto con la barra de progreso inferior."
        ),
        "imagen": "paso_4.png",
        "objetivo": "frame_log_container",
        "etiqueta": "PASO 5 · MONITOREA EL LOG AQUÍ",
        "apunta": "arriba",
    },
    {
        "titulo": "6. Historial, revisión del Excel y CRM",
        "texto": (
            "1. En '✅ Historial de descargas', haz clic en '📂 Abrir' para ver el Excel generado.\n"
            "2. Valida código, descripción, cantidad y la columna '¿HOMOLOGADO?' (en rojo NO).\n"
            "3. Envía el archivo por correo al área comercial o pulsa '🔗 Crear oportunidad en CRM'."
        ),
        "imagen": "paso_5.png",
        "objetivo": "frame_history",
        "etiqueta": "PASO 6 · ABRE EL HISTORIAL Y CRM",
        "apunta": "abajo",
    },
]


def cargar_mostrar_ayuda_inicio() -> bool:
    try:
        if CONFIG_AYUDA.exists():
            data = json.loads(CONFIG_AYUDA.read_text(encoding="utf-8"))
            return bool(data.get("mostrar_inicio", True))
    except (OSError, ValueError):
        pass
    return True


def guardar_mostrar_ayuda_inicio(valor: bool):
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


def crear_indicador_3d_img(texto: str, apunta: str = "abajo", bg_fondo: str = "#F5F5F5") -> Image.Image:
    """Badge 3D moderno con sombra, bisel brillante y dedito 3D señalando."""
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
    c_top, c_bot = (31, 56, 100), (29, 78, 216)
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


class GuiaRiopaila:
    """Controlador del instructivo interactivo 3D para Descarga Riopaila."""

    def __init__(self, app):
        self.app = app
        self.activa = False
        self.paso = 0
        self._panel = None
        self._indicador = None
        self._borde = None
        self._anim_job = None
        self._anim_fase = 0
        self._base_pos = (0, 0)
        self._ind_img = None
        self._paso_img = None
        self.mostrar_inicio = tk.BooleanVar(value=cargar_mostrar_ayuda_inicio())

        app.bind("<Escape>", lambda _e: self.cerrar() if self.activa else None)
        app.bind("<Right>", lambda _e: self.mover(1) if self.activa else None)
        app.bind("<Left>", lambda _e: self.mover(-1) if self.activa else None)

    def alternar(self):
        if self.activa:
            self.cerrar()
        else:
            self.iniciar()

    def iniciar(self):
        self.activa = True
        self.paso = 0
        if hasattr(self.app, "btn_ayuda"):
            self.app.btn_ayuda.configure(text="✖ Cerrar Ayuda", bg="#FEF08A", fg="#713F12")
        self._mostrar_paso()

    def cerrar(self):
        self.activa = False
        if self._anim_job is not None:
            self.app.after_cancel(self._anim_job)
            self._anim_job = None
        if hasattr(self.app, "btn_ayuda"):
            self.app.btn_ayuda.configure(text="? Ayuda", bg="#1F3864", fg="white")
        for w in (self._panel, self._indicador, self._borde):
            if w is not None:
                w.destroy()
        self._panel = None
        self._indicador = None
        self._borde = None
        self._ind_img = None
        self._paso_img = None

    def mover(self, delta: int):
        nuevo = self.paso + delta
        if 0 <= nuevo < len(PASOS_RIOPAILA):
            self.paso = nuevo
            self._mostrar_paso()
        elif nuevo >= len(PASOS_RIOPAILA):
            self.cerrar()

    def _animar(self):
        if not self.activa or self._indicador is None or not self._indicador.winfo_exists():
            return
        self._anim_fase = (self._anim_fase + 1) % 6
        offset_y = (0, -2, -4, -5, -4, -2)[self._anim_fase]
        bx, by = self._base_pos
        self._indicador.place(x=bx, y=by + offset_y)
        self._anim_job = self.app.after(110, self._animar)

    def _ampliar_imagen(self, ruta: Path, titulo: str):
        visor = tk.Toplevel(self.app)
        visor.title(titulo)
        visor.configure(bg="#0F172A")
        max_w = max(640, int(self.app.winfo_screenwidth() * 0.8))
        max_h = max(480, int(self.app.winfo_screenheight() * 0.8))
        try:
            with Image.open(ruta) as im:
                im_rgb = im.convert("RGB")
                im_rgb.thumbnail((max_w, max_h), Image.LANCZOS)
                foto = ImageTk.PhotoImage(im_rgb)
        except OSError:
            visor.destroy()
            return
        visor._foto_grande = foto
        tk.Label(visor, image=foto, bg="#0F172A", bd=0).pack(padx=12, pady=12)
        tk.Label(visor, text="Haz clic o pulsa Esc para cerrar la vista ampliada",
                 font=("Segoe UI", 9), fg="#CBD5E1", bg="#0F172A").pack(pady=(0, 10))
        visor.bind("<Button-1>", lambda _e: visor.destroy())
        visor.bind("<Escape>", lambda _e: visor.destroy())

    def _mostrar_paso(self):
        if not self.activa:
            return
        self.app.update_idletasks()
        paso = PASOS_RIOPAILA[self.paso]
        total = len(PASOS_RIOPAILA)

        if self._anim_job is not None:
            self.app.after_cancel(self._anim_job)
            self._anim_job = None

        for w in (self._panel, self._indicador, self._borde):
            if w is not None:
                w.destroy()

        win_w = max(self.app.winfo_width(), 880)
        win_h = max(self.app.winfo_height(), 680)

        target = getattr(self.app, paso["objetivo"], None)
        if target is not None and target.winfo_exists():
            tx = target.winfo_rootx() - self.app.winfo_rootx()
            ty = target.winfo_rooty() - self.app.winfo_rooty()
            tw = target.winfo_width()
            th = target.winfo_height()

            self._borde = tk.Frame(self.app, bg="#2563EB")
            self._borde.place(x=max(0, tx - 3), y=max(0, ty - 3), width=tw + 6, height=4)

            ind_pil = crear_indicador_3d_img(paso["etiqueta"], apunta=paso["apunta"], bg_fondo="#F5F5F5")
            self._ind_img = ImageTk.PhotoImage(ind_pil)
            self._indicador = tk.Label(self.app, image=self._ind_img, bg="#F5F5F5", bd=0, highlightthickness=0)

            ind_x = max(12, min(tx + 8, win_w - ind_pil.width - 12))
            if paso["apunta"] == "arriba":
                ind_y = min(win_h - ind_pil.height - 10, max(64, ty + 4))
            else:
                ind_y = max(64, ty - ind_pil.height - 4)
            self._base_pos = (ind_x, ind_y)
            self._anim_fase = 0
            self._indicador.place(x=ind_x, y=ind_y)
            self._indicador.lift()
            self._animar()

        borde_panel = tk.Frame(self.app, bg="#1F3864", padx=2, pady=2)
        self._panel = borde_panel
        tk.Frame(borde_panel, bg="#3B82F6", height=4).pack(fill="x")
        panel = tk.Frame(borde_panel, bg="#FFFFFF", padx=18, pady=14)
        panel.pack(fill="both", expand=True)

        top = tk.Frame(panel, bg="#FFFFFF")
        top.pack(fill="x", pady=(0, 6))
        tk.Label(
            top, text=f"INSTRUCTIVO RIOPAILA · PASO {self.paso + 1} DE {total}",
            font=("Segoe UI", 9, "bold"), fg="#1F3864", bg="#EFF6FF", padx=10, pady=4,
        ).pack(side="left")
        puntos = "  ".join("●" if i == self.paso else "○" for i in range(total))
        tk.Label(top, text=puntos, font=("Segoe UI", 10), fg="#2563EB", bg="#FFFFFF").pack(side="left", padx=10)
        tk.Button(
            top, text="✖", font=("Segoe UI", 10, "bold"), fg="#64748B", bg="#FFFFFF",
            activebackground="#F1F5F9", relief="flat", cursor="hand2", command=self.cerrar,
        ).pack(side="right")

        tk.Label(panel, text=paso["titulo"], font=("Segoe UI", 13, "bold"), fg="#0F172A",
                 bg="#FFFFFF", anchor="w").pack(fill="x", pady=(2, 6))

        cuerpo = tk.Frame(panel, bg="#FFFFFF")
        cuerpo.pack(fill="x", pady=(0, 8))

        ruta_img = CARPETA_INSTRUCTIVO / paso["imagen"]
        self._paso_img = None
        if ruta_img.exists():
            try:
                with Image.open(ruta_img) as im:
                    im_rgb = im.convert("RGB")
                    im_rgb.thumbnail((250, 175), Image.LANCZOS)
                    self._paso_img = ImageTk.PhotoImage(im_rgb)
                marco_img = tk.Frame(cuerpo, bg="#E2E8F0", padx=1, pady=1)
                marco_img.pack(side="right", padx=(14, 0), anchor="n")
                lbl_img = tk.Label(marco_img, image=self._paso_img, bg="#FFFFFF", cursor="hand2")
                lbl_img.pack()
                lbl_img.bind("<Button-1>", lambda _e, r=ruta_img, t=paso["titulo"]: self._ampliar_imagen(r, t))
                tk.Label(marco_img, text="🔍 Clic para ampliar imagen", font=("Segoe UI", 8),
                         fg="#1D4ED8", bg="#EFF6FF", pady=3).pack(fill="x")
            except OSError:
                pass

        tk.Label(cuerpo, text=paso["texto"], font=("Segoe UI", 9), fg="#334155", bg="#FFFFFF",
                 justify="left", wraplength=380 if self._paso_img else 620,
                 anchor="nw").pack(side="left", fill="both", expand=True)

        tk.Checkbutton(
            panel, text="Mostrar esta guía automáticamente al iniciar",
            variable=self.mostrar_inicio,
            command=lambda: guardar_mostrar_ayuda_inicio(self.mostrar_inicio.get()),
            font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF", activebackground="#FFFFFF",
            selectcolor="#FFFFFF", cursor="hand2", anchor="w",
        ).pack(fill="x", pady=(2, 10))

        nav = tk.Frame(panel, bg="#FFFFFF")
        nav.pack(fill="x")
        if self.paso > 0:
            tk.Button(
                nav, text="← Anterior", font=("Segoe UI", 9, "bold"), fg="#1F3864", bg="#EFF6FF",
                activebackground="#DBEAFE", relief="flat", cursor="hand2", padx=14, pady=7,
                command=lambda: self.mover(-1),
            ).pack(side="left")

        tk.Button(
            nav, text="Desactivar guía", font=("Segoe UI", 9), fg="#64748B", bg="#F1F5F9",
            activebackground="#E2E8F0", relief="flat", cursor="hand2", padx=12, pady=7,
            command=lambda: (self.mostrar_inicio.set(False), guardar_mostrar_ayuda_inicio(False), self.cerrar()),
        ).pack(side="left", padx=8 if self.paso > 0 else 0)

        es_ultimo = self.paso == total - 1
        tk.Button(
            nav, text="Finalizar ✔" if es_ultimo else "Siguiente →",
            font=("Segoe UI", 9, "bold"), fg="#FFFFFF",
            bg="#15803D" if es_ultimo else "#1F3864",
            activebackground="#166534" if es_ultimo else "#1D4ED8",
            activeforeground="#FFFFFF", relief="flat", cursor="hand2", padx=16, pady=7,
            command=lambda: self.mover(1),
        ).pack(side="right")

        panel_w = 680
        panel_x = max(20, (win_w - panel_w) // 2)
        if paso["objetivo"] in ("btn_exportar", "frame_history"):
            panel_y = 85
        elif paso["objetivo"] == "frame_log_container":
            panel_x = 30
            panel_y = max(140, int(win_h * 0.35))
        else:
            panel_y = max(140, int(win_h * 0.42))

        borde_panel.place(x=panel_x, y=panel_y, width=panel_w)
        borde_panel.lift()
