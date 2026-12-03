"""Interfaz Matriz para abrir cada generador de planos (EXIROS, SUPLOS, SIDOC, RIOPAILA y MANUELITA) en procesos independientes."""
import os
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageTk

# Importar actualizador centralizado
try:
    import actualizador_matriz
except ImportError:
    actualizador_matriz = None

CARPETA = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
if getattr(sys, "frozen", False) and CARPETA.name.lower() == "dist" and (CARPETA.parent / "multimedia").exists():
    CARPETA = CARPETA.parent
EMPAQUETADO = getattr(sys, "frozen", False)


def ruta_recurso(relativa: str) -> Path:
    """Busca un recurso en multimedia/ local, en la carpeta padre o dentro de _MEIPASS."""
    candidatos = [CARPETA / relativa, CARPETA.parent / relativa]
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidatos.append(Path(sys._MEIPASS) / relativa)
    for ruta in candidatos:
        if ruta.exists():
            return ruta
    return candidatos[0]


ICONO_APP = ruta_recurso("multimedia/dddddd.ico")
LOGO_AGROPARTS = ruta_recurso("multimedia/dddddd.PNG")

GENERADORES = [
    {
        "id": "exiros",
        "script": "EXIROS/interfaz_planos.py",
        "titulo": "EXIROS",
        "titulo_pill": "GENERADOR EXIROS",
        "logo": "multimedia/logo para exiros.jpg",
        "subtitulo": "Generador de Planos y Solicitudes Exiros",
        "descripcion": (
            "Genera planos de Exiros desde Word (.docx) o texto\n"
            "pegado, actualiza automáticamente el Excel de control\n"
            "y genera documentos Word de solicitud con imágenes."
        ),
        "color": "#004B9B",
        "color_hover": "#003B7A",
        "borde_card": "#60A5FA",
        "onda_clara": "#93C5FD",
        "onda_media": "#3B82F6",
        "onda_oscura": "#1D4ED8",
        "carpeta_salida": CARPETA / "EXIROS" / "solicitudes",
        "texto_carpeta": "Abrir Carpeta Solicitudes",
    },
    {
        "id": "suplos",
        "script": "interfaz_suplos.py",
        "titulo": "SUPLOS",
        "titulo_pill": "GENERADOR SUPLOS",
        "logo": "multimedia/logo para suplos.png",
        "subtitulo": "Generador de Formato Comercial SUPLOS",
        "descripcion": (
            "Genera planos de SUPLOS desde Word (.docx) o texto\n"
            "pegado, registra número de proceso, cliente, comprador\n"
            "y fecha límite, y genera el Formato Comercial de licitación\n"
            "en Word."
        ),
        "color": "#006837",
        "color_hover": "#00502A",
        "borde_card": "#6EE7B7",
        "onda_clara": "#A7F3D0",
        "onda_media": "#34D399",
        "onda_oscura": "#059669",
        "carpeta_salida": CARPETA / "SUPLOS" / "formatos",
        "texto_carpeta": "Abrir Carpeta Formatos",
    },
    {
        "id": "sidoc",
        "script": "interfaz_sidoc.py",
        "titulo": "SIDOC",
        "titulo_pill": "GENERADOR SIDOC",
        "logo": "multimedia/logo para sidoc.png",
        "subtitulo": "Generador de Formato Comercial SIDOC",
        "descripcion": (
            "Genera correos/planos de SIDOC (Abastyc) desde texto o\n"
            "Excel y programa automáticamente la hora 10:00:00 a. m.\n"
            "a la fecha límite, y genera el Formato Comercial diligenciado\n"
            "para Auditoría."
        ),
        "color": "#B84308",
        "color_btn": "#D35400",
        "color_hover": "#B04500",
        "borde_card": "#FDBA74",
        "onda_clara": "#FED7AA",
        "onda_media": "#FB923C",
        "onda_oscura": "#EA580C",
        "carpeta_salida": CARPETA / "SIDOC" / "formatos",
        "texto_carpeta": "Abrir Carpeta Formatos",
    },
    {
        "id": "riopaila",
        "script": Path(r"c:\Users\gestion.ti\Desktop\exiros\exiros\PROYECTO DESCARGAS RIOPAILAa\main.py"),
        "externo": True,
        "titulo": "RIOPAILA",
        "titulo_pill": "GENERADOR RIOPAILA",
        "logo": "multimedia/logo para riopaila.png",
        "subtitulo": "Generador de Procesos Riopaila",
        "descripcion": (
            "Ejecuta la interfaz independiente de\n"
            "Riopaila para descargar procesos de\n"
            "RioAliados, consultar historial,\n"
            "exportar Excel y gestionar el CRM."
        ),
        "color": "#6B21A8",
        "color_btn": "#7E22CE",
        "color_hover": "#581C87",
        "borde_card": "#D8B4FE",
        "onda_clara": "#E9D5FF",
        "onda_media": "#C084FC",
        "onda_oscura": "#9333EA",
        "carpeta_salida": Path(r"c:\Users\gestion.ti\Desktop\exiros\exiros\PROYECTO DESCARGAS RIOPAILAa\descargas"),
        "texto_carpeta": "Abrir Carpeta Descargas",
    },
    {
        "id": "manuelita",
        "script": Path(r"c:\Users\gestion.ti\Desktop\MANUELITA AUTOMATITACION\interfaz_manuelita_azul_blanco.py"),
        "externo": True,
        "titulo": "MANUELITA",
        "titulo_pill": "GENERADOR MANUELITA",
        "logo": "multimedia/logo para manuelita.png",
        "subtitulo": "Extractor Procesos Manuelita",
        "descripcion": (
            "Ejecuta la interfaz independiente de\n"
            "Manuelita para extraer procesos,\n"
            "procesar documentos y actualizar\n"
            "el Excel automáticamente."
        ),
        "color": "#0F766E",
        "color_btn": "#0D9488",
        "color_hover": "#115E59",
        "borde_card": "#5EEAD4",
        "onda_clara": "#99F6E4",
        "onda_media": "#2DD4BF",
        "onda_oscura": "#0F766E",
        "carpeta_salida": Path(r"c:\Users\gestion.ti\Desktop\MANUELITA AUTOMATITACION\descargas"),
        "texto_carpeta": "Abrir Carpeta Descargas",
    },
]

PASOS_AYUDA = [
    {
        "titulo": "1. Bienvenido al Panel Matriz",
        "texto": (
            "Esta ventana central reúne todos los generadores de planos y descargas "
            "en un solo lugar.\n\n"
            "• Cada aplicativo se abre en su propia ventana independiente.\n"
            "• Puedes abrir varios aplicativos al mismo tiempo sin cerrar este panel."
        ),
        "objetivo": "header",
        "etiqueta": "PANEL PRINCIPAL DE ACCESO",
        "apunta": "arriba",
    },
    {
        "titulo": "2. Tarjetas por Empresa",
        "texto": (
            "Cada columna corresponde a una empresa o portal diferente: "
            "EXIROS, SUPLOS, SIDOC, RIOPAILA y MANUELITA.\n\n"
            "En la parte superior verás el logo de la empresa y debajo un resumen "
            "general de lo que realiza ese aplicativo."
        ),
        "objetivo": "tarjeta_0",
        "etiqueta": "TARJETA DE APLICATIVO",
        "apunta": "abajo",
    },
    {
        "titulo": "3. Cómo ingresar a cada aplicativo",
        "texto": (
            "Para abrir cualquiera de los programas, solo haz clic en su botón "
            "principal de color (por ejemplo, 'Abrir EXIROS', 'Abrir SUPLOS', etc.).\n\n"
            "• Se abrirá una ventana nueva con el aplicativo seleccionado.\n"
            "• El Panel Matriz permanecerá abierto por si necesitas ingresar a otro."
        ),
        "objetivo": "btn_abrir_0",
        "etiqueta": "CLIC AQUÍ PARA ABRIR",
        "apunta": "abajo",
    },
    {
        "titulo": "4. Acceso directo a las carpetas de salida",
        "texto": (
            "Debajo de cada botón principal tienes un botón blanco con borde de color "
            "('Abrir Carpeta Solicitudes', 'Abrir Carpeta Formatos' o 'Abrir Carpeta Descargas').\n\n"
            "• Al pulsarlo se abrirá el Explorador de Windows directamente en la carpeta "
            "donde ese aplicativo guarda sus archivos generados."
        ),
        "objetivo": "btn_carpeta_0",
        "etiqueta": "VER ARCHIVOS GENERADOS",
        "apunta": "abajo",
    },
    {
        "titulo": "5. Ventana ajustable y Ayuda disponible",
        "texto": (
            "Puedes agrandar, achicar o maximizar esta ventana libremente usando los bordes "
            "o el botón de maximizar arriba a la derecha.\n\n"
            "Si necesitas volver a ver esta guía paso a paso, haz clic nuevamente en el "
            "botón '? Modo Ayuda' en la barra superior."
        ),
        "objetivo": "btn_ayuda",
        "etiqueta": "REACTIVA LA AYUDA AQUÍ",
        "apunta": "arriba",
    },
]


def abrir_generador(gen, lbl_estado=None):
    """Abre el generador seleccionado en un proceso nuevo e independiente."""
    programa = gen["id"]
    es_externo = gen.get("externo", False)
    script_path = Path(gen["script"]) if es_externo else CARPETA / gen["script"]
    workdir = script_path.parent if es_externo else CARPETA

    if not script_path.exists():
        messagebox.showerror(
            "Archivo no encontrado",
            f"No se encontró el archivo del generador:\n{script_path}",
        )
        return

    # Para aplicaciones externas, usar pythonw.exe (sin ventana de consola)
    if es_externo:
        # Buscar pythonw.exe
        python_exe = Path(sys.executable)
        pythonw_exe = python_exe.with_name("pythonw.exe")
        
        if pythonw_exe.exists():
            comando = [str(pythonw_exe), str(script_path)]
        else:
            # Fallback a python.exe si pythonw no existe
            comando = ["python", str(script_path)]
        
        try:
            subprocess.Popen(
                comando,
                cwd=str(workdir),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if lbl_estado is not None:
                lbl_estado.configure(text=f"✔ Generador {gen['titulo']} abierto")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo abrir {gen['titulo']}:\n{e}")
    else:
        python_sys = shutil.which("pythonw") or shutil.which("python")
        if EMPAQUETADO:
            if python_sys and script_path.exists():
                comando = [python_sys, str(script_path)]
            else:
                comando = [sys.executable, f"--{programa}"]
        else:
            ejecutable = Path(sys.executable)
            pythonw = ejecutable.with_name("pythonw.exe")
            interprete = str(pythonw if pythonw.exists() else ejecutable)
            comando = [interprete, str(script_path)]

        try:
            subprocess.Popen(
                comando,
                cwd=str(workdir),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if lbl_estado is not None:
                lbl_estado.configure(text=f"✔ Generador {gen['titulo']} abierto")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo abrir {gen['titulo']}:\n{e}")


def abrir_carpeta(ruta: Path):
    """Abre una carpeta en el Explorador de Windows, creándola si no existe."""
    try:
        ruta.mkdir(parents=True, exist_ok=True)
        os.startfile(ruta)
    except OSError as e:
        messagebox.showerror("Error", f"No se pudo abrir la carpeta:\n{ruta}\n\n{e}")


def poner_icono(ventana):
    """Pone el icono de la aplicación en la ventana y en la barra de tareas de Windows."""
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.matriz")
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


def hex_rgb(color_hex: str) -> tuple[int, int, int]:
    color_hex = color_hex.lstrip("#")
    return tuple(int(color_hex[i:i + 2], 16) for i in (0, 2, 4))


def fuente_sistema(tam: int, bold: bool = False):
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


def cargar_imagen_ajustada(ruta: Path, max_w: int, max_h: int) -> Image.Image | None:
    if not ruta.exists():
        return None
    try:
        im = Image.open(ruta).convert("RGBA")
        im.thumbnail((max(1, max_w), max(1, max_h)), Image.LANCZOS)
        return im
    except (OSError, ValueError):
        return None


def dibujar_icono_carpeta(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, color: tuple, ancho_trazo: int = 3):
    """Dibuja un icono limpio de carpeta."""
    tab_w = int(w * 0.42)
    tab_h = int(h * 0.18)
    draw.rounded_rectangle([x, y, x + tab_w, y + tab_h * 2], radius=3, outline=color, width=ancho_trazo)
    draw.rounded_rectangle([x, y + tab_h, x + w, y + h], radius=4, outline=color, fill=None, width=ancho_trazo)


def dibujar_icono_documento(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, color: tuple):
    """Dibuja un icono pequeño de documento con líneas."""
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, outline=color, width=3)
    for i in range(3):
        ly = y + int(h * (0.32 + i * 0.2))
        draw.line([x + 6, ly, x + w - 6, ly], fill=color, width=2)


def crear_banner_azul(ancho: int, alto: int, es_header: bool = True) -> Image.Image:
    """Genera el fondo azul corporativo con degradado y ondas suaves (optimizado en C)."""
    ancho = max(ancho, 100)
    alto = max(alto, 20)

    # Degradado horizontal rápido de 256x1 escalado en C
    grad_1d = Image.new("RGBA", (256, 1))
    c1 = (0, 42, 102)
    c2 = (0, 74, 153)
    grad_1d.putdata([
        (
            int(c1[0] + (c2[0] - c1[0]) * x / 255),
            int(c1[1] + (c2[1] - c1[1]) * x / 255),
            int(c1[2] + (c2[2] - c1[2]) * x / 255),
            255,
        )
        for x in range(256)
    ])
    im = grad_1d.resize((ancho, alto), Image.BILINEAR)

    overlay = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    if es_header:
        od.pieslice([int(ancho * 0.62), -int(alto * 0.6), int(ancho * 1.15), int(alto * 1.6)],
                    start=90, end=270, fill=(25, 118, 210, 55))
        od.pieslice([int(ancho * 0.76), -int(alto * 0.2), int(ancho * 1.25), int(alto * 1.8)],
                    start=110, end=260, fill=(56, 152, 236, 45))
    else:
        od.pieslice([-int(ancho * 0.15), -int(alto * 0.5), int(ancho * 0.35), int(alto * 1.8)],
                    start=270, end=90, fill=(25, 118, 210, 55))
        od.pieslice([int(ancho * 0.72), -int(alto * 0.3), int(ancho * 1.18), int(alto * 1.7)],
                    start=100, end=260, fill=(33, 130, 224, 50))
    return Image.alpha_composite(im, overlay).convert("RGB")


def crear_imagen_tarjeta(gen: dict, ancho: int, alto: int) -> Image.Image:
    """Dibuja la tarjeta redondeada con ondas superiores, logo de empresa, pill de título y subtítulo."""
    s = 2
    w, h = max(ancho * s, 200), max(alto * s, 300)
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))

    borde_rgb = hex_rgb(gen["borde_card"])
    color_rgb = hex_rgb(gen["color"])
    clara_rgb = hex_rgb(gen["onda_clara"])
    media_rgb = hex_rgb(gen["onda_media"])
    oscura_rgb = hex_rgb(gen["onda_oscura"])

    radio = 28
    capa_ondas = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    od = ImageDraw.Draw(capa_ondas)
    # Simplificado: solo 2 ondas en lugar de 5
    od.ellipse([int(w * 0.74), -int(h * 0.14), int(w * 1.18), int(h * 0.16)], fill=(*clara_rgb, 170))
    od.ellipse([int(w * 0.12), -int(h * 0.02), int(w * 0.88), int(h * 0.22)], fill=(255, 255, 255, 240))

    mascara = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([2, 2, w - 3, h - 3], radius=radio, fill=255)
    im.paste(capa_ondas, (0, 0), mascara)
    draw = ImageDraw.Draw(im)

    draw.rounded_rectangle([2, 2, w - 3, h - 3], radius=radio, outline=(*borde_rgb, 255), width=4)

    logo = cargar_imagen_ajustada(ruta_recurso(gen["logo"]), int(w * 0.62), int(h * 0.16))
    if logo is not None:
        lx = (w - logo.width) // 2
        ly = int(h * 0.045) + (int(h * 0.15) - logo.height) // 2
        im.paste(logo, (lx, ly), logo)

    pill_x1, pill_x2 = int(w * 0.055), int(w * 0.945)
    pill_y1, pill_y2 = int(h * 0.24), int(h * 0.325)
    draw.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=22, fill=(*color_rgb, 255))
    tam_pill = max(22, int(w * 0.062))
    f_pill = fuente_sistema(tam_pill, bold=True)
    bbox = draw.textbbox((0, 0), gen["titulo_pill"], font=f_pill)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((w - tw) // 2, pill_y1 + (pill_y2 - pill_y1 - th) // 2 - 4),
              gen["titulo_pill"], font=f_pill, fill=(255, 255, 255, 255))

    sub_y = int(h * 0.355)
    ico_x = int(w * 0.065)
    dibujar_icono_documento(draw, ico_x, sub_y, 28, 36, (*color_rgb, 255))
    tam_sub = max(16, int(w * 0.038))
    f_sub = fuente_sistema(tam_sub, bold=True)
    draw.text((ico_x + 38, sub_y + 5), gen["subtitulo"], font=f_sub, fill=(15, 23, 42, 255))

    sep_y = int(h * 0.43)
    draw.line([int(w * 0.055), sep_y, int(w * 0.945), sep_y], fill=(226, 232, 240, 255), width=2)

    tam_desc = max(15, int(w * 0.036))
    f_desc = fuente_sistema(tam_desc, bold=False)
    draw.multiline_text((int(w * 0.06), int(h * 0.46)), gen["descripcion"],
                        font=f_desc, fill=(51, 65, 85, 255), spacing=max(6, int(h * 0.01)))

    return im.resize((ancho, alto), Image.BILINEAR).convert("RGB")


def crear_boton_principal_img(gen: dict, ancho: int, alto: int, hover: bool = False) -> Image.Image:
    s = 2
    w, h = max(ancho * s, 100), max(alto * s, 40)
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(im)

    color_hex = gen["color_hover"] if hover else gen.get("color_btn", gen["color"])
    color_rgb = hex_rgb(color_hex)

    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(*color_rgb, 255))
    dibujar_icono_carpeta(draw, int(w * 0.08), int(h * 0.28), int(h * 0.38), int(h * 0.30),
                          (255, 255, 255, 255), ancho_trazo=4)

    f_btn = fuente_sistema(max(20, int(h * 0.23)), bold=True)
    texto = f"Abrir\n{gen['titulo']}"
    bbox = draw.multiline_textbbox((0, 0), texto, font=f_btn, align="center", spacing=4)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text(((w - tw) // 2, (h - th) // 2 - 4), texto, font=f_btn,
                        fill=(255, 255, 255, 255), align="center", spacing=4)

    ax = int(w * 0.88)
    ay = h // 2
    draw.line([(ax - 10, ay - 14), (ax + 6, ay), (ax - 10, ay + 14)], fill=(255, 255, 255, 255), width=5)

    return im.resize((ancho, alto), Image.BILINEAR).convert("RGB")


def crear_boton_secundario_img(gen: dict, ancho: int, alto: int, hover: bool = False) -> Image.Image:
    s = 2
    w, h = max(ancho * s, 100), max(alto * s, 30)
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(im)

    color_rgb = hex_rgb(gen.get("color_btn", gen["color"]))
    fondo_rgb = hex_rgb(gen["onda_clara"]) if hover else (255, 255, 255)
    fondo = (*fondo_rgb, 70 if hover else 255)

    draw.rounded_rectangle([2, 2, w - 3, h - 3], radius=20, fill=fondo, outline=(*color_rgb, 255), width=3)
    f_sec = fuente_sistema(max(17, int(h * 0.30)), bold=True)
    bbox = draw.textbbox((0, 0), gen["texto_carpeta"], font=f_sec)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    ico_w = int(h * 0.42)
    ico_h = int(h * 0.34)
    espacio = 12
    total_w = ico_w + espacio + tw
    inicio_x = max(12, (w - total_w) // 2)

    dibujar_icono_carpeta(draw, inicio_x, (h - ico_h) // 2, ico_w, ico_h, (*color_rgb, 255), ancho_trazo=3)
    draw.text((inicio_x + ico_w + espacio, (h - th) // 2 - 4), gen["texto_carpeta"], font=f_sec,
              fill=(*color_rgb, 255))

    return im.resize((ancho, alto), Image.BILINEAR).convert("RGB")


def crear_indicador_3d_img(texto: str, apunta: str = "abajo", bg_fondo: str = "#FFFFFF") -> Image.Image:
    """Dibuja un badge 3D moderno con sombra, flecha grande y cursor/mano señalando."""
    s = 3  # Aumentar escala para mejor visibilidad
    f_txt = fuente_sistema(13 * s, bold=True)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bbox = tmp.textbbox((0, 0), texto, font=f_txt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    pad_x = 20 * s
    hand_area = 50 * s
    pill_w = hand_area + tw + pad_x * 2
    pill_h = 50 * s
    margen = 15 * s
    
    # Espacio extra para la flecha
    arrow_space = 40 * s if apunta in ("arriba", "abajo") else 0
    
    w = pill_w + margen * 2
    h = pill_h + margen * 2 + arrow_space

    fondo_rgb = hex_rgb(bg_fondo)
    lienzo = Image.new("RGBA", (w, h), (*fondo_rgb, 0))

    # Posición del pill
    pill_y = arrow_space if apunta == "abajo" else margen
    
    # 1. Sombra del pill
    sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sombra)
    sd.rounded_rectangle(
        [margen, pill_y + 4 * s, margen + pill_w, pill_y + pill_h + 4 * s],
        radius=25 * s,
        fill=(15, 23, 42, 100),
    )
    sombra = sombra.filter(ImageFilter.GaussianBlur(radius=4 * s))
    lienzo = Image.alpha_composite(lienzo, sombra)

    # 2. Cuerpo del pill azul con degradado
    pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    grad = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    c_top = (37, 99, 235)     # #2563EB - Azul brillante
    c_bot = (29, 78, 216)     # #1D4ED8 - Azul oscuro
    for y in range(pill_h):
        t = y / max(pill_h - 1, 1)
        r = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
        g = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
        b = int(c_top[2] + (c_bot[2] - c_top[2]) * t)
        gd.line([(0, y), (pill_w, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (pill_w, pill_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=25 * s, fill=255)
    pill.paste(grad, (0, 0), mask)

    pd = ImageDraw.Draw(pill)
    # Borde brillante
    pd.rounded_rectangle([2, 2, pill_w - 3, pill_h - 3], radius=24 * s, outline=(147, 197, 253, 220), width=3)
    # Brillo superior
    pd.arc([6, 3, pill_w - 7, pill_h // 2], start=180, end=360, fill=(255, 255, 255, 120), width=3)

    # 3. CURSOR/MANO señalando (más grande y visible)
    hx = 22 * s
    hy = pill_h // 2
    
    # Círculo amarillo brillante detrás (efecto de clic)
    pd.ellipse([hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s],
               fill=(250, 204, 21, 255), outline=(254, 240, 138, 255), width=3)
    # Brillo en el círculo
    pd.ellipse([hx - 10 * s, hy - 11 * s, hx + 4 * s, hy - 3 * s], fill=(254, 249, 195, 200))

    # CURSOR/MANO más grande y clara
    cx = hx + 2 * s
    cy = hy
    
    # Mano blanca con borde oscuro (estilo cursor)
    if apunta == "arriba":
        # Palma
        pd.rounded_rectangle([cx - 8 * s, cy - 3 * s, cx + 8 * s, cy + 12 * s], radius=5 * s,
                             fill=(255, 255, 255, 255), outline=(30, 41, 59, 255), width=3)
        # Dedo índice apuntando arriba
        pd.rounded_rectangle([cx - 4 * s, cy - 16 * s, cx + 4 * s, cy + 3 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(30, 41, 59, 255), width=3)
        # Brillo en el dedo
        pd.ellipse([cx - 2 * s, cy - 12 * s, cx + 2 * s, cy - 8 * s], fill=(220, 220, 220, 180))
    else:
        # Palma
        pd.rounded_rectangle([cx - 8 * s, cy - 12 * s, cx + 8 * s, cy + 3 * s], radius=5 * s,
                             fill=(255, 255, 255, 255), outline=(30, 41, 59, 255), width=3)
        # Dedo índice apuntando abajo
        pd.rounded_rectangle([cx - 4 * s, cy - 3 * s, cx + 4 * s, cy + 16 * s], radius=4 * s,
                             fill=(255, 255, 255, 255), outline=(30, 41, 59, 255), width=3)
        # Brillo en el dedo
        pd.ellipse([cx - 2 * s, cy + 8 * s, cx + 2 * s, cy + 12 * s], fill=(220, 220, 220, 180))

    # 4. Texto con sombra
    tx = hand_area + pad_x // 2
    ty = (pill_h - th) // 2 - 2 * s
    # Sombra del texto
    pd.text((tx + 2, ty + 2), texto, font=f_txt, fill=(15, 23, 42, 140))
    # Texto principal
    pd.text((tx, ty), texto, font=f_txt, fill=(255, 255, 255, 255))

    lienzo.paste(pill, (margen, pill_y), pill)
    
    # 5. FLECHA GRANDE apuntando al botón (más visible que la mano)
    arrow_draw = ImageDraw.Draw(lienzo)
    arrow_x = margen + pill_w // 2
    
    if apunta == "abajo":
        # Flecha apuntando abajo (desde el pill hacia el botón)
        arrow_y = pill_y + pill_h + 5 * s
        # Línea vertical gruesa
        arrow_draw.line([(arrow_x, arrow_y), (arrow_x, arrow_y + 25 * s)], 
                       fill=(37, 99, 235, 255), width=8)
        # Punta de flecha (triángulo)
        points = [
            (arrow_x, arrow_y + 30 * s),  # Punta
            (arrow_x - 12 * s, arrow_y + 15 * s),  # Izquierda
            (arrow_x + 12 * s, arrow_y + 15 * s)   # Derecha
        ]
        arrow_draw.polygon(points, fill=(37, 99, 235, 255), outline=(29, 78, 216, 255), width=2)
    else:
        # Flecha apuntando arriba (desde el pill hacia arriba)
        arrow_y = pill_y - 5 * s
        # Línea vertical gruesa
        arrow_draw.line([(arrow_x, arrow_y), (arrow_x, arrow_y - 25 * s)], 
                       fill=(37, 99, 235, 255), width=8)
        # Punta de flecha (triángulo)
        points = [
            (arrow_x, arrow_y - 30 * s),  # Punta
            (arrow_x - 12 * s, arrow_y - 15 * s),  # Izquierda
            (arrow_x + 12 * s, arrow_y - 15 * s)   # Derecha
        ]
        arrow_draw.polygon(points, fill=(37, 99, 235, 255), outline=(29, 78, 216, 255), width=2)

    return lienzo.resize((w // s, h // s), Image.LANCZOS).convert("RGB")


class InterfazMatriz(tk.Tk):
    def __init__(self):
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.matriz")
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.title("Interfaz Matriz - Generadores de Planos")
        poner_icono(self)
        self.ancho = 1340
        self.alto = 620
        self.minsize(1100, 540)
        self.resizable(True, True)
        self.configure(bg="#FFFFFF")

        self._imagenes = []
        self._resize_job = None
        self._ultimo_tam = (0, 0)
        self._tarjetas_ui = []

        # Estado del Modo Ayuda
        self._ayuda_activa = False
        self._ayuda_paso = 0
        self._ayuda_panel = None
        self._ayuda_indicador = None
        self._ayuda_borde = None
        self._ayuda_anim_job = None
        self._ayuda_anim_fase = 0
        self._ayuda_base_pos = (0, 0)
        self._ayuda_ind_img = None

        self._centrar_ventana(self.ancho, self.alto)

        # Contenedores principales
        self.header_lbl = tk.Label(self, bd=0, highlightthickness=0, bg="#002A66")
        self.header_lbl.pack(fill="x")

        self.btn_ayuda = tk.Button(
            self.header_lbl,
            text="?  Modo Ayuda",
            font=("Segoe UI", 10, "bold"),
            fg="#003B7A",
            bg="#FFFFFF",
            activebackground="#DBEAFE",
            activeforeground="#002A66",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=self.alternar_ayuda,
        )

        self.btn_actualizar = tk.Button(
            self.header_lbl,
            text="🔄  Actualizar Sistema",
            font=("Segoe UI", 10, "bold"),
            fg="#FFFFFF",
            bg="#15803D",
            activebackground="#166534",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=self.verificar_actualizaciones,
        )

        self.cuerpo = tk.Frame(self, bg="#FFFFFF")
        self.cuerpo.pack(fill="both", expand=True, padx=16, pady=12)

        self.footer_lbl = tk.Label(self, bd=0, highlightthickness=0, bg="#002A66")
        self.footer_lbl.pack(fill="x", side="bottom")

        self._renderizar_todo(self.ancho, self.alto)
        self.bind("<Configure>", self._al_redimensionar)
        self.bind("<Escape>", lambda _e: self.cerrar_ayuda() if self._ayuda_activa else None)
        self.bind("<Right>", lambda _e: self._mover_ayuda(1) if self._ayuda_activa else None)
        self.bind("<Left>", lambda _e: self._mover_ayuda(-1) if self._ayuda_activa else None)

    def _centrar_ventana(self, ancho, alto):
        self.update_idletasks()
        x = max((self.winfo_screenwidth() - ancho) // 2, 0)
        y = max((self.winfo_screenheight() - alto) // 2, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _guardar_tk(self, pil_img: Image.Image) -> ImageTk.PhotoImage:
        foto = ImageTk.PhotoImage(pil_img)
        self._imagenes.append(foto)
        return foto

    def _al_redimensionar(self, evento):
        if evento.widget is not self:
            return
        nuevo_tam = (evento.width, evento.height)
        if nuevo_tam == self._ultimo_tam or evento.width < 400 or evento.height < 300:
            return
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(70, lambda w=evento.width, h=evento.height: self._renderizar_todo(w, h))

    def _renderizar_todo(self, ancho: int, alto: int):
        self._resize_job = None
        self._ultimo_tam = (ancho, alto)
        self.ancho = ancho
        self.alto = alto

        # Limpiar imágenes previas y tarjetas
        self._imagenes.clear()
        for child in self.cuerpo.winfo_children():
            child.destroy()
        self._tarjetas_ui.clear()

        self._construir_header(ancho)
        self._construir_cuerpo(ancho, alto)
        self._construir_footer(ancho)

        if self._ayuda_activa:
            self.after(20, self._mostrar_paso_ayuda)

    def _construir_header(self, ancho: int):
        h_alto = 90
        fondo_pil = crear_banner_azul(ancho, h_alto, es_header=True).convert("RGBA")

        logo = cargar_imagen_ajustada(LOGO_AGROPARTS, 180, 72)
        if logo is not None:
            fondo_pil.paste(logo, (26, (h_alto - logo.height) // 2), logo)

        draw = ImageDraw.Draw(fondo_pil)
        sep_x = 222
        draw.line([(sep_x, 16), (sep_x, h_alto - 16)], fill=(255, 255, 255, 90), width=2)

        f_titulo = fuente_sistema(23 if ancho >= 1200 else 20, bold=True)
        f_sub = fuente_sistema(13 if ancho >= 1200 else 11, bold=False)
        draw.text((sep_x + 24, 19), "PANEL MATRIZ DE GENERADORES DE PLANOS", font=f_titulo, fill=(255, 255, 255, 255))
        draw.text((sep_x + 24, 53),
                  "Seleccione el generador de planos que desea abrir (cada uno se ejecuta en su propia ventana independiente)",
                  font=f_sub, fill=(219, 234, 254, 255))

        foto = self._guardar_tk(fondo_pil.convert("RGB"))
        self.header_lbl.configure(image=foto)
        self.btn_ayuda.place(x=max(ancho - 165, 260), y=26)
        self.btn_actualizar.place(x=max(ancho - 360, 65), y=26)

    def _construir_cuerpo(self, ancho: int, alto: int):
        area_w = max(ancho - 36, 980)
        area_h = max(alto - 170, 360)

        n = len(GENERADORES)
        gap = 8
        card_w = max(195, (area_w - gap * (n + 1)) // n)
        card_h = max(340, area_h - 10)
        btn1_w = max(165, card_w - 30)
        btn1_h = max(50, min(68, int(card_h * 0.14)))
        btn2_w = btn1_w
        btn2_h = max(34, min(44, int(card_h * 0.09)))

        y_btn1 = int(card_h * 0.70)
        y_btn2 = y_btn1 + btn1_h + max(8, int(card_h * 0.022))

        for idx, gen in enumerate(GENERADORES):
            self.cuerpo.columnconfigure(idx, weight=1)
            self.cuerpo.rowconfigure(0, weight=1)
            card_img = self._guardar_tk(crear_imagen_tarjeta(gen, card_w, card_h))

            canvas = tk.Canvas(self.cuerpo, width=card_w, height=card_h, bg="#FFFFFF", bd=0, highlightthickness=0)
            canvas.grid(row=0, column=idx, padx=3)
            canvas.create_image(0, 0, anchor="nw", image=card_img)

            img_p = self._guardar_tk(crear_boton_principal_img(gen, btn1_w, btn1_h, hover=False))
            btn_abrir = tk.Label(canvas, image=img_p, bg="#FFFFFF", bd=0, highlightthickness=0, cursor="hand2")
            btn_abrir.place(x=(card_w - btn1_w) // 2, y=y_btn1)
            btn_abrir.bind("<Button-1>", lambda _e, g=gen: abrir_generador(g))

            def _enter_p(_e, b=btn_abrir, g=gen, w=btn1_w, h=btn1_h):
                if not hasattr(b, "_hover_img"):
                    b._hover_img = self._guardar_tk(crear_boton_principal_img(g, w, h, hover=True))
                b.configure(image=b._hover_img)

            btn_abrir.bind("<Enter>", _enter_p)
            btn_abrir.bind("<Leave>", lambda _e, b=btn_abrir, i=img_p: b.configure(image=i))

            img_s = self._guardar_tk(crear_boton_secundario_img(gen, btn2_w, btn2_h, hover=False))
            btn_carpeta = tk.Label(canvas, image=img_s, bg="#FFFFFF", bd=0, highlightthickness=0, cursor="hand2")
            btn_carpeta.place(x=(card_w - btn2_w) // 2, y=y_btn2)
            btn_carpeta.bind("<Button-1>", lambda _e, r=gen["carpeta_salida"]: abrir_carpeta(r))

            def _enter_s(_e, b=btn_carpeta, g=gen, w=btn2_w, h=btn2_h):
                if not hasattr(b, "_hover_img"):
                    b._hover_img = self._guardar_tk(crear_boton_secundario_img(g, w, h, hover=True))
                b.configure(image=b._hover_img)

            btn_carpeta.bind("<Enter>", _enter_s)
            btn_carpeta.bind("<Leave>", lambda _e, b=btn_carpeta, i=img_s: b.configure(image=i))

            self._tarjetas_ui.append({
                "canvas": canvas,
                "btn_abrir": btn_abrir,
                "btn_carpeta": btn_carpeta,
            })

    def _construir_footer(self, ancho: int):
        f_alto = 52
        fondo_pil = crear_banner_azul(ancho, f_alto, es_header=False)
        foto = self._guardar_tk(fondo_pil)
        self.footer_lbl.configure(image=foto)

    # ========== NUEVO SISTEMA DE AYUDA MODERNO ==========
    def alternar_ayuda(self):
        """Activar/desactivar el sistema de ayuda interactivo"""
        if self._ayuda_activa:
            self.cerrar_ayuda()
        else:
            self._ayuda_activa = True
            self._ayuda_paso = 0
            self.btn_ayuda.configure(text="✖  Cerrar Tutorial", bg="#FEF08A", fg="#713F12")
            self._crear_overlay_oscuro()
            self._mostrar_paso_ayuda()

    def cerrar_ayuda(self):
        """Cerrar el sistema de ayuda"""
        self._ayuda_activa = False
        
        # Cancelar animaciones
        if self._ayuda_anim_job is not None:
            self.after_cancel(self._ayuda_anim_job)
            self._ayuda_anim_job = None
        
        # Restaurar botón
        self.btn_ayuda.configure(text="?  Modo Ayuda", bg="#FFFFFF", fg="#003B7A")
        
        # Eliminar todos los elementos del tutorial
        for widget in (self._ayuda_panel, self._ayuda_indicador, self._ayuda_borde, 
                      getattr(self, '_ayuda_overlay', None), 
                      getattr(self, '_ayuda_spotlight', None),
                      getattr(self, '_ayuda_mano', None)):
            if widget is not None and hasattr(widget, 'destroy'):
                widget.destroy()
        
        self._ayuda_panel = None
        self._ayuda_indicador = None
        self._ayuda_borde = None
        self._ayuda_ind_img = None
        if hasattr(self, '_ayuda_overlay'):
            self._ayuda_overlay = None
        if hasattr(self, '_ayuda_spotlight'):
            self._ayuda_spotlight = None
        if hasattr(self, '_ayuda_mano'):
            self._ayuda_mano = None

    def _crear_overlay_oscuro(self):
        """Crear overlay oscuro semi-transparente que no bloquee todo"""
        # NO crear overlay por ahora - causar problemas de visualización
        # En su lugar, solo oscureceremos con el spotlight
        pass
    
    def _crear_spotlight(self, x, y, width, height):
        """Crear efecto de spotlight en el elemento objetivo"""
        if hasattr(self, '_ayuda_spotlight') and self._ayuda_spotlight:
            self._ayuda_spotlight.destroy()
        
        # Obtener el color de fondo de la ventana principal
        bg_color = '#FFFFFF'  # Fondo blanco del cuerpo
        
        # Frame transparente para el borde luminoso
        self._ayuda_spotlight = tk.Frame(self, bg=bg_color, highlightthickness=0)
        self._ayuda_spotlight.place(x=x-6, y=y-6, width=width+12, height=height+12)
        
        # Canvas para dibujar solo el borde (sin tapar el fondo)
        canvas = tk.Canvas(self._ayuda_spotlight, bg=bg_color, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        
        # Borde azul luminoso animado (efecto glow)
        for i in range(4):
            # Colores del azul al azul claro (efecto de resplandor)
            intensidad = 60 + i * 30
            color = f'#{intensidad:02x}{130+i*15:02x}{246:02x}'
            canvas.create_rectangle(
                i*2, i*2, width+12-i*2, height+12-i*2,
                outline=color, width=3, fill=''
            )
        
        self._ayuda_spotlight.lift()

    def _crear_senalador_mano(self, target_x, target_y, apunta="abajo"):
        """Crear señalador con mano y flecha curva apuntando directamente al botón"""
        if hasattr(self, '_ayuda_mano') and self._ayuda_mano:
            self._ayuda_mano.destroy()
        
        # Tamaño del señalador
        ancho = 100
        alto = 120
        
        # Canvas para el señalador (SIN intentar transparencia que causa problemas)
        self._ayuda_mano = tk.Canvas(self, highlightthickness=0)
        
        # Configurar fondo del mismo color que la ventana
        bg_color = self.cget('bg') if self.cget('bg') else '#FFFFFF'
        self._ayuda_mano.configure(bg=bg_color)
        
        # Posicionar según dirección
        if apunta == "abajo":
            # Señalador arriba del botón
            x = target_x - ancho // 2
            y = target_y - alto - 15
            
            # Dibujar flecha apuntando hacia abajo
            # Línea
            self._ayuda_mano.create_line(
                ancho//2, 30, ancho//2, alto-15,
                width=5, fill='#3B82F6', arrow=tk.LAST, arrowshape=(20, 25, 8)
            )
            
            # Mano/círculo amarillo con dedo
            # Círculo principal (palma)
            self._ayuda_mano.create_oval(
                ancho//2-18, 10, ancho//2+18, 46,
                fill='#FBBF24', outline='#F59E0B', width=3
            )
            
            # Dedo índice apuntando hacia abajo
            self._ayuda_mano.create_oval(
                ancho//2-8, 5, ancho//2+8, 35,
                fill='#FBBF24', outline='#F59E0B', width=3
            )
            
            # Brillo en la mano
            self._ayuda_mano.create_oval(
                ancho//2-6, 15, ancho//2+6, 27,
                fill='#FDE68A', outline=''
            )
            
        elif apunta == "arriba":
            # Señalador abajo del botón
            x = target_x - ancho // 2
            y = target_y + 15
            
            # Flecha hacia arriba
            self._ayuda_mano.create_line(
                ancho//2, alto-30, ancho//2, 15,
                width=5, fill='#3B82F6', arrow=tk.FIRST, arrowshape=(20, 25, 8)
            )
            
            # Mano
            self._ayuda_mano.create_oval(
                ancho//2-18, alto-46, ancho//2+18, alto-10,
                fill='#FBBF24', outline='#F59E0B', width=3
            )
            
            # Dedo
            self._ayuda_mano.create_oval(
                ancho//2-8, alto-35, ancho//2+8, alto-5,
                fill='#FBBF24', outline='#F59E0B', width=3
            )
            
            # Brillo
            self._ayuda_mano.create_oval(
                ancho//2-6, alto-27, ancho//2+6, alto-15,
                fill='#FDE68A', outline=''
            )
        
        self._ayuda_mano.place(x=x, y=y, width=ancho, height=alto)
        self._ayuda_mano.lift()
        self._animar_senalador()
    
    def _animar_senalador(self):
        """Animar el señalador con efecto de pulsación"""
        if not self._ayuda_activa or not hasattr(self, '_ayuda_mano') or self._ayuda_mano is None:
            return
        
        try:
            if not self._ayuda_mano.winfo_exists():
                return
        except:
            return
        
        self._ayuda_anim_fase = (self._ayuda_anim_fase + 1) % 20
        
        # Efecto de escala (pulsación)
        if self._ayuda_anim_fase < 10:
            scale = 1.0 + (self._ayuda_anim_fase / 10) * 0.1
        else:
            scale = 1.1 - ((self._ayuda_anim_fase - 10) / 10) * 0.1
        
        # Movimiento vertical suave
        offset = int((self._ayuda_anim_fase % 10) * 0.5)
        
        self._ayuda_anim_job = self.after(80, self._animar_senalador)

    def _mostrar_paso_ayuda(self):
        """Mostrar el paso actual del tutorial"""
        if not self._ayuda_activa:
            return
        
        self.update_idletasks()
        paso = PASOS_AYUDA[self._ayuda_paso]
        total = len(PASOS_AYUDA)
        
        # Limpiar elementos previos
        if self._ayuda_anim_job is not None:
            self.after_cancel(self._ayuda_anim_job)
            self._ayuda_anim_job = None
        
        for widget in (self._ayuda_panel, self._ayuda_indicador, self._ayuda_borde,
                      getattr(self, '_ayuda_spotlight', None),
                      getattr(self, '_ayuda_mano', None)):
            if widget is not None and hasattr(widget, 'destroy'):
                widget.destroy()
        
        # Obtener elemento objetivo
        target = self._widget_objetivo(paso["objetivo"])
        
        if target is not None and target.winfo_exists():
            # Coordenadas del elemento
            tx = target.winfo_rootx() - self.winfo_rootx()
            ty = target.winfo_rooty() - self.winfo_rooty()
            tw = target.winfo_width()
            th = target.winfo_height()
            
            # Centro del elemento para señalar
            center_x = tx + tw // 2
            center_y = ty + th // 2
            
            # Crear spotlight (borde azul luminoso)
            self._crear_spotlight(tx, ty, tw, th)
            
            # Crear señalador con mano
            self._crear_senalador_mano(center_x, center_y, apunta=paso["apunta"])
        
        # Crear ventana flotante del tutorial
        self._crear_ventana_tutorial(paso, total)
    
    def _crear_ventana_tutorial(self, paso, total):
        """Crear ventana flotante moderna del tutorial"""
        # Contenedor principal con sombra
        contenedor = tk.Frame(self, bg='#E2E8F0')
        self._ayuda_panel = contenedor
        
        # Frame principal con bordes redondeados (simulados)
        panel = tk.Frame(contenedor, bg='#FFFFFF', padx=0, pady=0)
        panel.pack(fill="both", expand=True, padx=3, pady=3)
        
        # ==== HEADER AZUL CON DEGRADADO ====
        header = tk.Frame(panel, bg='#1E40AF', height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        # Título del header
        header_content = tk.Frame(header, bg='#1E40AF')
        header_content.pack(fill="both", expand=True, padx=20, pady=15)
        
        tk.Label(
            header_content,
            text="💡 Tutorial del Sistema",
            font=("Segoe UI", 14, "bold"),
            fg="#FFFFFF",
            bg='#1E40AF'
        ).pack(side="left")
        
        # Botón cerrar en header
        btn_cerrar = tk.Label(
            header_content,
            text="✖",
            font=("Segoe UI", 16, "bold"),
            fg="#FFFFFF",
            bg='#1E40AF',
            cursor="hand2"
        )
        btn_cerrar.pack(side="right")
        btn_cerrar.bind("<Button-1>", lambda e: self.cerrar_ayuda())
        
        # ==== INDICADOR DE PROGRESO ====
        progreso_frame = tk.Frame(panel, bg='#F8FAFC', height=50)
        progreso_frame.pack(fill="x")
        progreso_frame.pack_propagate(False)
        
        progreso_content = tk.Frame(progreso_frame, bg='#F8FAFC')
        progreso_content.pack(expand=True)
        
        tk.Label(
            progreso_content,
            text=f"Paso {self._ayuda_paso + 1} de {total}",
            font=("Segoe UI", 10, "bold"),
            fg='#64748B',
            bg='#F8FAFC'
        ).pack(side="left", padx=(20, 10))
        
        # Puntos de progreso
        puntos_frame = tk.Frame(progreso_content, bg='#F8FAFC')
        puntos_frame.pack(side="left")
        
        for i in range(total):
            color = '#3B82F6' if i <= self._ayuda_paso else '#CBD5E1'
            tamano = 10 if i == self._ayuda_paso else 8
            canvas = tk.Canvas(puntos_frame, width=tamano, height=tamano, 
                             bg='#F8FAFC', highlightthickness=0)
            canvas.pack(side="left", padx=3)
            canvas.create_oval(2, 2, tamano-2, tamano-2, fill=color, outline=color)
        
        # ==== CONTENIDO ====
        contenido = tk.Frame(panel, bg='#FFFFFF', padx=30, pady=25)
        contenido.pack(fill="both", expand=True)
        
        # Título del paso
        tk.Label(
            contenido,
            text=paso["titulo"],
            font=("Segoe UI", 13, "bold"),
            fg='#0F172A',
            bg='#FFFFFF',
            anchor="w",
            justify="left"
        ).pack(fill="x", pady=(0, 12))
        
        # Descripción
        tk.Label(
            contenido,
            text=paso["texto"],
            font=("Segoe UI", 10),
            fg='#475569',
            bg='#FFFFFF',
            anchor="w",
            justify="left",
            wraplength=480
        ).pack(fill="x", pady=(0, 20))
        
        # ==== BOTONES DE NAVEGACIÓN ====
        botones = tk.Frame(panel, bg='#F8FAFC', height=70)
        botones.pack(fill="x")
        botones.pack_propagate(False)
        
        botones_content = tk.Frame(botones, bg='#F8FAFC')
        botones_content.pack(fill="x", padx=30, pady=15)
        
        # Botón Anterior
        if self._ayuda_paso > 0:
            btn_anterior = tk.Button(
                botones_content,
                text="← Anterior",
                font=("Segoe UI", 10, "bold"),
                fg='#3B82F6',
                bg='#EFF6FF',
                activebackground='#DBEAFE',
                activeforeground='#2563EB',
                relief="flat",
                cursor="hand2",
                padx=20,
                pady=10,
                command=lambda: self._mover_ayuda(-1),
                borderwidth=0
            )
            btn_anterior.pack(side="left")
        
        # Botón Omitir
        btn_omitir = tk.Button(
            botones_content,
            text="Omitir tutorial",
            font=("Segoe UI", 9),
            fg='#94A3B8',
            bg='#F8FAFC',
            activebackground='#E2E8F0',
            activeforeground='#64748B',
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=8,
            command=self.cerrar_ayuda,
            borderwidth=0
        )
        btn_omitir.pack(side="left", padx=10)
        
        # Botón Siguiente/Finalizar
        es_ultimo = self._ayuda_paso == total - 1
        texto_btn = "Finalizar ✓" if es_ultimo else "Siguiente →"
        color_btn = '#15803D' if es_ultimo else '#3B82F6'
        color_hover = '#166534' if es_ultimo else '#2563EB'
        
        btn_siguiente = tk.Button(
            botones_content,
            text=texto_btn,
            font=("Segoe UI", 10, "bold"),
            fg='#FFFFFF',
            bg=color_btn,
            activebackground=color_hover,
            activeforeground='#FFFFFF',
            relief="flat",
            cursor="hand2",
            padx=25,
            pady=10,
            command=lambda: self._mover_ayuda(1),
            borderwidth=0
        )
        btn_siguiente.pack(side="right")
        
        # Posicionar ventana
        panel_w = 550
        panel_h = 320
        panel_x = max(30, (self.ancho - panel_w) // 2)
        
        if paso["objetivo"] == "header":
            panel_y = 120
        elif paso["objetivo"] in ("btn_abrir_0", "btn_carpeta_0"):
            panel_y = max(100, int(self.alto * 0.20))
        else:
            panel_y = max(150, int(self.alto * 0.25))
        
        contenedor.place(x=panel_x, y=panel_y, width=panel_w, height=panel_h)
        contenedor.lift()

    def verificar_actualizaciones(self):
        """Verificar y aplicar actualizaciones de todo el sistema"""
        print("=" * 60)
        print("DEBUG: Botón 'Actualizar Sistema' presionado")
        print("=" * 60)
        
        if actualizador_matriz is None:
            print("ERROR: actualizador_matriz es None")
            messagebox.showerror(
                "Error",
                "No se encontró el módulo de actualización.\n"
                "Verifica que el archivo actualizador_matriz.py esté presente."
            )
            return
        
        try:
            print("Llamando a actualizador_matriz.verificar_y_actualizar()...")
            actualizador_matriz.verificar_y_actualizar(self)
            print("Función completada sin errores")
        except Exception as e:
            import traceback
            print("ERROR en verificar_actualizaciones:")
            print(traceback.format_exc())
            messagebox.showerror(
                "Error",
                f"Ocurrió un error al verificar actualizaciones:\n{e}\n\nVer consola para detalles."
            )


    def _mover_ayuda(self, delta: int):
        """Mover al siguiente o anterior paso del tutorial"""
        nuevo = self._ayuda_paso + delta
        if 0 <= nuevo < len(PASOS_AYUDA):
            self._ayuda_paso = nuevo
            self._mostrar_paso_ayuda()
        elif nuevo >= len(PASOS_AYUDA):
            self.cerrar_ayuda()

    def _widget_objetivo(self, clave: str):
        """Obtener el widget objetivo para el paso actual"""
        if clave == "header":
            return self.header_lbl
        if clave == "btn_ayuda":
            return self.btn_ayuda
        if clave == "btn_actualizar":
            return self.btn_actualizar
        if clave == "tarjeta_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["canvas"]
        if clave == "btn_abrir_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["btn_abrir"]
        if clave == "btn_carpeta_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["btn_carpeta"]
        return None


def main():
    if "--exiros" in sys.argv:
        exiros_dir = str(CARPETA / "EXIROS")
        if exiros_dir not in sys.path:
            sys.path.insert(0, exiros_dir)
        from interfaz_planos import App
        App().mainloop()
    elif "--suplos" in sys.argv:
        from interfaz_suplos import App
        App().mainloop()
    elif "--sidoc" in sys.argv:
        from interfaz_sidoc import App
        App().mainloop()
    else:
        InterfazMatriz().mainloop()


if __name__ == "__main__":
    main()
