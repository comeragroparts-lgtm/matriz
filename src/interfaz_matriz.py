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

# Detectar si estamos en src/ o en raíz empaquetada
if getattr(sys, "frozen", False):
    # Ejecutable: usar carpeta del .exe
    CARPETA = Path(sys.executable).resolve().parent
else:
    # Desarrollo: estamos en src/, subir un nivel
    CARPETA = Path(__file__).resolve().parent.parent

EMPAQUETADO = getattr(sys, "frozen", False)

# Si está empaquetado, agregar paths necesarios para los módulos
if EMPAQUETADO:
    # Agregar _internal al path para que encuentre los módulos empaquetados
    internal_path = CARPETA / "_internal"
    if internal_path.exists() and str(internal_path) not in sys.path:
        sys.path.insert(0, str(internal_path))
    # Agregar apps al path
    apps_path = internal_path / "apps" if internal_path.exists() else CARPETA / "apps"
    if apps_path.exists() and str(apps_path) not in sys.path:
        sys.path.insert(0, str(apps_path))


def ruta_recurso(relativa: str) -> Path:
    """Busca un recurso en assets/ local o dentro de _MEIPASS."""
    candidatos = [CARPETA / relativa]
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidatos.append(Path(sys._MEIPASS) / relativa)
    for ruta in candidatos:
        if ruta.exists():
            return ruta
    return candidatos[0]


ICONO_APP = ruta_recurso("assets/images/dddddd.ico")
LOGO_AGROPARTS = ruta_recurso("assets/images/dddddd.PNG")

GENERADORES = [
    {
        "id": "exiros",
        "script": "apps/app_exiros/interfaz_planos.py",
        "titulo": "EXIROS",
        "titulo_pill": "GENERADOR EXIROS",
        "logo": "assets/logos/logo para exiros.jpg",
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
        "carpeta_salida": CARPETA / "apps" / "app_exiros" / "solicitudes",
        "texto_carpeta": "Abrir Carpeta Solicitudes",
    },
    {
        "id": "suplos",
        "script": "apps/app_suplos/interfaz_suplos.py",
        "titulo": "SUPLOS",
        "titulo_pill": "GENERADOR SUPLOS",
        "logo": "assets/logos/logo para suplos.png",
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
        "carpeta_salida": CARPETA / "apps" / "app_suplos" / "formatos",
        "texto_carpeta": "Abrir Carpeta Formatos",
    },
    {
        "id": "sidoc",
        "script": "apps/app_sidoc/interfaz_sidoc.py",
        "titulo": "SIDOC",
        "titulo_pill": "GENERADOR SIDOC",
        "logo": "assets/logos/logo para sidoc.png",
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
        "carpeta_salida": CARPETA / "apps" / "app_sidoc" / "formatos",
        "texto_carpeta": "Abrir Carpeta Formatos",
    },
    {
        "id": "riopaila",
        "script": CARPETA / "apps" / "app_riopaila" / "main.py",
        "externo": True,
        "titulo": "RIOPAILA",
        "titulo_pill": "GENERADOR RIOPAILA",
        "logo": "assets/logos/logo para riopaila.png",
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
        "carpeta_salida": CARPETA / "apps" / "app_riopaila" / "descargas",
        "texto_carpeta": "Abrir Carpeta Descargas",
    },
    {
        "id": "manuelita",
        "script": CARPETA / "apps" / "app_manuelita" / "interfaz_manuelita.py",
        "externo": True,
        "titulo": "MANUELITA",
        "titulo_pill": "GENERADOR MANUELITA",
        "logo": "assets/logos/logo para manuelita.png",
        "subtitulo": "Extractor Procesos Manuelita",
        "descripcion": (
            "Ejecuta la interfaz independiente de\n"
            "Manuelita para extraer procesos,\n"
            "procesar documentos y actualizar\n"
            "el Excel autom├íticamente."
        ),
        "color": "#0F766E",
        "color_btn": "#0D9488",
        "color_hover": "#115E59",
        "borde_card": "#5EEAD4",
        "onda_clara": "#99F6E4",
        "onda_media": "#2DD4BF",
        "onda_oscura": "#0F766E",
        "carpeta_salida": CARPETA / "apps" / "app_manuelita" / "descargas",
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
    
    # Determinar ruta del script
    if es_externo:
        if EMPAQUETADO:
            # En empaquetado, los scripts externos están en _internal/apps/
            script_path = CARPETA / "_internal" / gen["script"].relative_to(CARPETA) if isinstance(gen["script"], Path) else CARPETA / "_internal" / gen["script"]
        else:
            script_path = Path(gen["script"]) if isinstance(gen["script"], Path) else CARPETA / gen["script"]
    else:
        script_path = CARPETA / gen["script"]
    
    workdir = script_path.parent if es_externo else CARPETA

    # Solo verificar existencia si NO está empaquetado y NO es externo
    if not EMPAQUETADO and not es_externo and not script_path.exists():
        messagebox.showerror(
            "Archivo no encontrado",
            f"No se encontró el archivo del generador:\n{script_path}",
        )
        return

    # Para aplicaciones externas, usar pythonw.exe (sin ventana de consola)
    if es_externo:
        # Verificar que el script existe cuando está empaquetado
        if EMPAQUETADO and not script_path.exists():
            messagebox.showerror(
                "Archivo no encontrado",
                f"No se encontró el script empaquetado:\n{script_path}",
            )
            return
        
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
                lbl_estado.configure(text=f"✓ Generador {gen['titulo']} abierto")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo abrir {gen['titulo']}:\n{e}")
    else:
        if EMPAQUETADO:
            # Cuando está empaquetado, ejecutar el mismo .exe con flag
            comando = [sys.executable, f"--{programa}"]
            workdir = Path(sys.executable).parent
        else:
            # En desarrollo, ejecutar el script Python directamente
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
                lbl_estado.configure(text=f"✓ Generador {gen['titulo']} abierto")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo abrir {gen['titulo']}:\n{e}")


def abrir_carpeta(ruta: Path):
    """Abre una carpeta en el Explorador de Windows, cre├índola si no existe."""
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

    # Degradado horizontal r├ípido de 256x1 escalado en C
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
    """Dibuja un badge 3D moderno con sombra, bisel brillante y dedito 3D señalando."""
    s = 2
    f_txt = fuente_sistema(14 * s, bold=True)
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


class SplashScreen(tk.Toplevel):
    """Pantalla de carga que se muestra mientras la aplicación se inicializa"""
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)  # Sin bordes de ventana
        
        # Tamaño y posición centrada
        width = 500
        height = 300
        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Fondo azul corporativo
        self.configure(bg="#002A66")
        
        # Frame contenedor
        container = tk.Frame(self, bg="#002A66")
        container.pack(expand=True, fill="both", padx=40, pady=40)
        
        # Logo (si existe)
        try:
            logo_img = Image.open(LOGO_AGROPARTS).convert("RGBA")
            logo_img.thumbnail((200, 100), Image.LANCZOS)
            self._logo_photo = ImageTk.PhotoImage(logo_img)
            logo_label = tk.Label(container, image=self._logo_photo, bg="#002A66")
            logo_label.pack(pady=(0, 20))
        except:
            pass
        
        # Título
        tk.Label(
            container,
            text="PANEL MATRIZ",
            font=("Segoe UI", 24, "bold"),
            fg="#FFFFFF",
            bg="#002A66"
        ).pack(pady=(0, 10))
        
        tk.Label(
            container,
            text="Generadores de Planos",
            font=("Segoe UI", 14),
            fg="#93C5FD",
            bg="#002A66"
        ).pack(pady=(0, 30))
        
        # Barra de progreso simulada
        progress_frame = tk.Frame(container, bg="#1D4ED8", height=4)
        progress_frame.pack(fill="x", pady=(0, 15))
        
        self._progress_bar = tk.Frame(progress_frame, bg="#60A5FA", height=4)
        self._progress_bar.place(x=0, y=0, relwidth=0, relheight=1)
        
        # Texto de estado
        self._status_label = tk.Label(
            container,
            text="Cargando aplicación...",
            font=("Segoe UI", 10),
            fg="#DBEAFE",
            bg="#002A66"
        )
        self._status_label.pack()
        
        # Animar barra de progreso
        self._progress = 0
        self._animate_progress()
        
        # Mantener al frente
        self.lift()
        self.attributes("-topmost", True)
        self.update()
    
    def _animate_progress(self):
        """Anima la barra de progreso"""
        if self._progress < 0.95:
            self._progress += 0.05
            self._progress_bar.place(x=0, y=0, relwidth=self._progress, relheight=1)
            self.after(50, self._animate_progress)
    
    def update_status(self, text):
        """Actualiza el texto de estado"""
        self._status_label.config(text=text)
        self.update()
    
    def finish(self):
        """Completa la barra y cierra el splash"""
        self._progress = 1.0
        self._progress_bar.place(x=0, y=0, relwidth=1.0, relheight=1)
        self._status_label.config(text="¡Listo!")
        self.update()
        self.after(300, self.destroy)


class InterfazMatriz(tk.Tk):
    def __init__(self):
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("agroparts.planos.matriz")
        except (OSError, AttributeError):
            pass
        super().__init__()
        
        # Ocultar ventana principal mientras carga
        self.withdraw()
        
        # Mostrar splash screen
        splash = SplashScreen(self)
        splash.update_status("Inicializando interfaz...")
        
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

        splash.update_status("Configurando ventana...")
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

        splash.update_status("Cargando contenido...")
        
        # Renderizar después de que la ventana esté lista (evita problemas de tamaño)
        def _finalizar_carga():
            self._renderizar_todo(self.ancho, self.alto)
            splash.update_status("Finalizando...")
            self.after(100, lambda: self._mostrar_ventana(splash))
        
        self.after(10, _finalizar_carga)
        
        self.bind("<Configure>", self._al_redimensionar)
        self.bind("<Escape>", lambda _e: self.cerrar_ayuda() if self._ayuda_activa else None)
        self.bind("<Right>", lambda _e: self._mover_ayuda(1) if self._ayuda_activa else None)
        self.bind("<Left>", lambda _e: self._mover_ayuda(-1) if self._ayuda_activa else None)
        
        # Configurar manejador de cierre para limpieza adecuada
        self.protocol("WM_DELETE_WINDOW", self._cerrar_aplicacion)
        
        # Verificar actualizaciones automáticamente al iniciar (después de 5 segundos, en background)
        self.after(5000, self._verificar_actualizacion_automatica)
    
    def _mostrar_ventana(self, splash):
        """Cierra el splash y muestra la ventana principal"""
        splash.finish()
        self.deiconify()  # Mostrar ventana principal
        self.lift()
        self.focus_force()
    
    def _cerrar_aplicacion(self):
        """Cierra la aplicación de manera limpia"""
        try:
            # Cancelar jobs pendientes
            if self._resize_job is not None:
                self.after_cancel(self._resize_job)
            if self._ayuda_anim_job is not None:
                self.after_cancel(self._ayuda_anim_job)
            
            # Limpiar recursos
            self._imagenes.clear()
            
            # Cerrar ayuda si está activa
            if self._ayuda_activa:
                self.cerrar_ayuda()
            
            # Destruir ventana
            self.quit()
            self.destroy()
        except Exception:
            # Si hay algún error, forzar cierre
            try:
                self.destroy()
            except:
                pass
            finally:
                sys.exit(0)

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
        # Ignorar cambios pequeños (menos de 20px) para evitar re-renders constantes
        if self._ultimo_tam != (0, 0):
            diff_w = abs(evento.width - self._ultimo_tam[0])
            diff_h = abs(evento.height - self._ultimo_tam[1])
            if diff_w < 20 and diff_h < 20:
                return
        if evento.width < 400 or evento.height < 300:
            return
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(150, lambda w=evento.width, h=evento.height: self._renderizar_todo(w, h))

    def _renderizar_todo(self, ancho: int, alto: int):
        self._resize_job = None
        self._ultimo_tam = (ancho, alto)
        self.ancho = ancho
        self.alto = alto

        # Limpiar im├ígenes previas y tarjetas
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
        # Asegurar que los botones estén siempre al frente
        self.btn_ayuda.lift()
        self.btn_actualizar.lift()

    def _construir_cuerpo(self, ancho: int, alto: int):
        area_w = max(ancho - 36, 980)
        area_h = max(alto - 170, 360)

        n = len(GENERADORES)
        gap = 8
        # Fijar tamaños más consistentes para evitar cambios bruscos
        card_w = max(220, (area_w - gap * (n + 1)) // n)
        card_h = max(380, area_h - 10)
        btn1_w = max(180, card_w - 30)
        btn1_h = max(55, min(68, int(card_h * 0.14)))
        btn2_w = btn1_w
        btn2_h = max(38, min(44, int(card_h * 0.09)))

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

    # ---------- Modo Ayuda (Tutorial paso a paso) ----------
    def alternar_ayuda(self):
        if self._ayuda_activa:
            self.cerrar_ayuda()
        else:
            self._ayuda_activa = True
            self._ayuda_paso = 0
            self.btn_ayuda.configure(text="✖  Cerrar Ayuda", bg="#FEF08A", fg="#713F12")
            self._mostrar_paso_ayuda()

    def cerrar_ayuda(self):
        self._ayuda_activa = False
        if self._ayuda_anim_job is not None:
            self.after_cancel(self._ayuda_anim_job)
            self._ayuda_anim_job = None
        self.btn_ayuda.configure(text="?  Modo Ayuda", bg="#FFFFFF", fg="#003B7A")
        for widget in (self._ayuda_panel, self._ayuda_indicador, self._ayuda_borde):
            if widget is not None:
                widget.destroy()
        self._ayuda_panel = None
        self._ayuda_indicador = None
        self._ayuda_borde = None
        self._ayuda_ind_img = None

    def _verificar_actualizacion_automatica(self):
        """Verifica en segundo plano si hay una nueva versión (sin bloquear la UI)"""
        if actualizador_matriz is None:
            return
        
        # Ejecutar en thread separado para no bloquear la UI
        import threading
        
        def verificar_en_background():
            try:
                import requests
                import json
                from pathlib import Path
                
                # Leer versión actual
                version_file = Path(__file__).parent / "version_matriz.json"
                if not version_file.exists():
                    return
                
                with open(version_file, "r", encoding="utf-8") as f:
                    local_data = json.load(f)
                
                version_local = local_data.get("version", "0.0.0")
                
                # Consultar GitHub con timeout corto (3 segundos)
                url = "https://raw.githubusercontent.com/comeragroparts-lgtm/matriz/main/version_matriz.json"
                response = requests.get(url, timeout=3)
                
                if response.status_code != 200:
                    return
                
                remote_data = response.json()
                version_remota = remote_data.get("version", "0.0.0")
                
                # Comparar versiones
                if version_remota > version_local:
                    # Mostrar aviso en el hilo principal (UI thread)
                    self.after(0, lambda: self._mostrar_aviso_actualizacion(version_local, version_remota))
            except Exception:
                # Fallo silencioso, no molestar al usuario
                pass
        
        # Iniciar verificación en background
        thread = threading.Thread(target=verificar_en_background, daemon=True)
        thread.start()
    
    def _mostrar_aviso_actualizacion(self, version_local, version_remota):
        """Muestra el popup de actualización disponible"""
        respuesta = messagebox.askyesno(
            "Nueva Actualización Disponible",
            f"Nueva actualización disponible.\n\n"
            f"Versión actual: {version_local}\n"
            f"Versión nueva: {version_remota}\n\n"
            f"¿Desea actualizar ahora?",
            icon="info"
        )
        
        if respuesta:
            self.verificar_actualizaciones()
    
    def verificar_actualizaciones(self):
        """Verificar y aplicar actualizaciones de todo el sistema"""
        if actualizador_matriz is None:
            messagebox.showerror(
                "Error",
                "No se encontró el módulo de actualización.\n"
                "Verifica que el archivo actualizador_matriz.py esté presente."
            )
            return
        
        try:
            actualizador_matriz.verificar_y_actualizar(self)
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Ocurrió un error al verificar actualizaciones:\n{e}"
            )

    def _mover_ayuda(self, delta: int):
        nuevo = self._ayuda_paso + delta
        if 0 <= nuevo < len(PASOS_AYUDA):
            self._ayuda_paso = nuevo
            self._mostrar_paso_ayuda()
        elif nuevo >= len(PASOS_AYUDA):
            self.cerrar_ayuda()

    def _animar_indicador(self):
        if not self._ayuda_activa or self._ayuda_indicador is None or not self._ayuda_indicador.winfo_exists():
            return
        self._ayuda_anim_fase = (self._ayuda_anim_fase + 1) % 6
        offset_y = (0, -2, -4, -5, -4, -2)[self._ayuda_anim_fase]
        bx, by = self._ayuda_base_pos
        self._ayuda_indicador.place(x=bx, y=by + offset_y)
        self._ayuda_anim_job = self.after(110, self._animar_indicador)

    def _widget_objetivo(self, clave: str):
        if clave == "header":
            return self.header_lbl
        if clave == "btn_ayuda":
            return self.btn_ayuda
        if clave == "tarjeta_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["canvas"]
        if clave == "btn_abrir_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["btn_abrir"]
        if clave == "btn_carpeta_0" and self._tarjetas_ui:
            return self._tarjetas_ui[0]["btn_carpeta"]
        return None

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

            ind_pil = crear_indicador_3d_img(paso["etiqueta"], apunta=paso["apunta"], bg_fondo="#002A66")
            self._ayuda_ind_img = ImageTk.PhotoImage(ind_pil)
            self._ayuda_indicador = tk.Label(
                self, image=self._ayuda_ind_img, bg="#002A66", bd=0, highlightthickness=0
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
            top, text=f"TUTORIAL - PASO {self._ayuda_paso + 1} DE {total}",
            font=("Segoe UI", 9, "bold"), fg="#1D4ED8", bg="#EFF6FF", padx=10, pady=4,
        ).pack(side="left")
        puntos = "  ".join("●" if i == self._ayuda_paso else "○" for i in range(total))
        tk.Label(top, text=puntos, font=("Segoe UI", 10), fg="#2563EB", bg="#FFFFFF").pack(side="left", padx=10)
        tk.Button(
            top, text="✖", font=("Segoe UI", 10, "bold"), fg="#64748B", bg="#FFFFFF",
            activebackground="#F1F5F9", relief="flat", cursor="hand2", command=self.cerrar_ayuda,
        ).pack(side="right")

        tk.Label(panel, text=paso["titulo"], font=("Segoe UI", 13, "bold"), fg="#0F172A",
                 bg="#FFFFFF", anchor="w").pack(fill="x", pady=(2, 6))

        tk.Label(panel, text=paso["texto"], font=("Segoe UI", 9), fg="#334155", bg="#FFFFFF",
                 justify="left", wraplength=620, anchor="nw").pack(fill="x", pady=(0, 10))

        nav = tk.Frame(panel, bg="#FFFFFF")
        nav.pack(fill="x")
        if self._ayuda_paso > 0:
            tk.Button(
                nav, text="← Anterior", font=("Segoe UI", 9, "bold"), fg="#1D4ED8", bg="#EFF6FF",
                activebackground="#DBEAFE", relief="flat", cursor="hand2", padx=14, pady=7,
                command=lambda: self._mover_ayuda(-1),
            ).pack(side="left")

        es_ultimo = self._ayuda_paso == total - 1
        tk.Button(
            nav, text="Finalizar ✔" if es_ultimo else "Siguiente →",
            font=("Segoe UI", 9, "bold"), fg="#FFFFFF",
            bg="#15803D" if es_ultimo else "#1D4ED8",
            activebackground="#166534" if es_ultimo else "#1E40AF",
            activeforeground="#FFFFFF", relief="flat", cursor="hand2", padx=16, pady=7,
            command=lambda: self._mover_ayuda(1),
        ).pack(side="right")

        panel_w = 690
        panel_x = max(20, (win_w - panel_w) // 2)
        if paso["objetivo"] in ("header", "btn_ayuda"):
            panel_y = max(130, int(win_h * 0.30))
        elif paso["objetivo"] in ("btn_abrir_0", "btn_carpeta_0"):
            panel_y = max(120, int(win_h * 0.42))
        else:
            panel_y = 120

        borde_panel.place(x=panel_x, y=panel_y, width=panel_w)
        borde_panel.lift()


def main():
    try:
        if "--exiros" in sys.argv:
            # Agregar directorio al path
            exiros_dir = str(CARPETA / "apps" / "app_exiros")
            if exiros_dir not in sys.path:
                sys.path.insert(0, exiros_dir)
            
            # Si está empaquetado, también intentar desde _internal
            if EMPAQUETADO:
                internal_exiros = str(CARPETA / "_internal" / "apps" / "app_exiros")
                if internal_exiros not in sys.path:
                    sys.path.insert(0, internal_exiros)
            
            from interfaz_planos import App
            app = App()
            app.mainloop()
        elif "--suplos" in sys.argv:
            suplos_dir = str(CARPETA / "apps" / "app_suplos")
            if suplos_dir not in sys.path:
                sys.path.insert(0, suplos_dir)
            
            if EMPAQUETADO:
                internal_suplos = str(CARPETA / "_internal" / "apps" / "app_suplos")
                if internal_suplos not in sys.path:
                    sys.path.insert(0, internal_suplos)
            
            from interfaz_suplos import App
            app = App()
            app.mainloop()
        elif "--sidoc" in sys.argv:
            sidoc_dir = str(CARPETA / "apps" / "app_sidoc")
            if sidoc_dir not in sys.path:
                sys.path.insert(0, sidoc_dir)
            
            if EMPAQUETADO:
                internal_sidoc = str(CARPETA / "_internal" / "apps" / "app_sidoc")
                if internal_sidoc not in sys.path:
                    sys.path.insert(0, internal_sidoc)
            
            from interfaz_sidoc import App
            app = App()
            app.mainloop()
        else:
            app = InterfazMatriz()
            app.mainloop()
    except KeyboardInterrupt:
        # Manejar Ctrl+C limpiamente
        pass
    except Exception as e:
        # En caso de error crítico, mostrar mensaje y salir
        try:
            messagebox.showerror("Error", f"Error al iniciar la aplicación:\n{str(e)}")
        except:
            pass
    finally:
        # Garantizar que Python salga completamente
        try:
            if 'app' in locals():
                app.quit()
        except:
            pass
        sys.exit(0)


if __name__ == "__main__":
    main()
