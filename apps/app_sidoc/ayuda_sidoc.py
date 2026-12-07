"""Guía interactiva paso a paso para SIDOC basada en el manual oficial."""
import json
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

BASE_DIR = Path(__file__).resolve().parent
CARPETA_INSTRUCTIVO = BASE_DIR.parent.parent / "assets" / "images" / "instructivo sidoc"
CONFIG_AYUDA = BASE_DIR / "config_ayuda.json"

PASOS_SIDOC = [
    {
        "titulo": "1. Cargar plano o correo de SIDOC",
        "texto": (
            "Tienes dos opciones para cargar información:\n\n"
            "• Cargar desde Word: Haz clic en 'Cargar desde Word' y selecciona el archivo .docx.\n"
            "• Pegar texto: Copia el contenido del correo de Abastyc y haz clic en 'Cargar Texto Pegado'."
        ),
        "imagen": "4535f04a-9119-4251-9b3b-545690dae044.png",
    },
    {
        "titulo": "2. Generar formatos comerciales",
        "texto": (
            "1. Una vez cargados los procesos, aparecerán en la tabla central.\n"
            "2. Verifica que los datos sean correctos (No. proceso, Cliente, Comprador, Fecha límite).\n"
            "3. Haz clic en 'Generar Formato' para crear los documentos Word.\n\n"
            "Los formatos se guardarán en la carpeta 'formatos' con el nombre:\n"
            "'Formato comercial - [No. proceso].docx'"
        ),
        "imagen": "4535f04a-9119-4251-9b3b-545690dae044.png",
    },
]


def cargar_mostrar_ayuda_inicio() -> bool:
    """Lee config_ayuda.json y devuelve si se debe mostrar la ayuda al inicio."""
    try:
        if CONFIG_AYUDA.exists():
            data = json.loads(CONFIG_AYUDA.read_text(encoding="utf-8"))
            return bool(data.get("mostrar_inicio", False))
    except (OSError, ValueError):
        pass
    return False


def guardar_mostrar_ayuda_inicio(valor: bool):
    """Guarda en config_ayuda.json si se debe mostrar la ayuda al inicio."""
    try:
        CONFIG_AYUDA.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_AYUDA.write_text(
            json.dumps({"mostrar_inicio": valor}, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
    except OSError:
        pass


class VentanaAyuda(tk.Toplevel):
    """Ventana modal de ayuda paso a paso con imágenes."""

    def __init__(self, padre):
        super().__init__(padre)
        self.title("Modo Ayuda - SIDOC")
        self.geometry("900x650")
        self.resizable(False, False)
        self.transient(padre)
        self.grab_set()

        self.paso_actual = 0
        self.imagenes_cache = {}

        # Frame principal
        frame_main = tk.Frame(self, bg="#FFFFFF")
        frame_main.pack(fill="both", expand=True)

        # Título
        self.lbl_titulo = tk.Label(
            frame_main,
            text="",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#142C4C",
            wraplength=850,
            justify="left"
        )
        self.lbl_titulo.pack(pady=(20, 10), padx=20)

        # Texto explicativo
        self.lbl_texto = tk.Label(
            frame_main,
            text="",
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#1E293B",
            wraplength=850,
            justify="left"
        )
        self.lbl_texto.pack(pady=(0, 15), padx=20)

        # Imagen
        self.lbl_imagen = tk.Label(frame_main, bg="#FFFFFF")
        self.lbl_imagen.pack(pady=10)

        # Botones navegación
        frame_botones = tk.Frame(frame_main, bg="#FFFFFF")
        frame_botones.pack(side="bottom", fill="x", pady=20)

        self.btn_anterior = tk.Button(
            frame_botones,
            text="← Anterior",
            font=("Segoe UI", 10),
            bg="#CBD5E1",
            fg="#1E293B",
            relief="flat",
            padx=20,
            pady=8,
            command=self.anterior
        )
        self.btn_anterior.pack(side="left", padx=(40, 10))

        self.lbl_progreso = tk.Label(
            frame_botones,
            text="",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B"
        )
        self.lbl_progreso.pack(side="left", expand=True)

        self.btn_siguiente = tk.Button(
            frame_botones,
            text="Siguiente →",
            font=("Segoe UI", 10, "bold"),
            bg="#142C4C",
            fg="#FFFFFF",
            relief="flat",
            padx=20,
            pady=8,
            command=self.siguiente
        )
        self.btn_siguiente.pack(side="right", padx=(10, 40))

        # Checkbox no volver a mostrar
        self.var_no_mostrar = tk.BooleanVar(value=False)
        chk = tk.Checkbutton(
            frame_main,
            text="No volver a mostrar al inicio",
            variable=self.var_no_mostrar,
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B",
            activebackground="#FFFFFF",
            selectcolor="#FFFFFF"
        )
        chk.pack(side="bottom", pady=(0, 10))

        self.mostrar_paso(0)

        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.winfo_screenheight() // 2) - (650 // 2)
        self.geometry(f"+{x}+{y}")

    def cargar_imagen(self, nombre):
        """Carga y redimensiona una imagen del instructivo."""
        if nombre in self.imagenes_cache:
            return self.imagenes_cache[nombre]

        ruta = CARPETA_INSTRUCTIVO / nombre
        if not ruta.exists():
            return None

        try:
            img = Image.open(ruta)
            # Redimensionar manteniendo aspecto
            ancho_max, alto_max = 850, 400
            ratio = min(ancho_max / img.width, alto_max / img.height)
            nuevo_ancho = int(img.width * ratio)
            nuevo_alto = int(img.height * ratio)
            img = img.resize((nuevo_ancho, nuevo_alto), Image.LANCZOS)
            foto = ImageTk.PhotoImage(img)
            self.imagenes_cache[nombre] = foto
            return foto
        except Exception:
            return None

    def mostrar_paso(self, indice):
        """Muestra el paso especificado."""
        if indice < 0 or indice >= len(PASOS_SIDOC):
            return

        self.paso_actual = indice
        paso = PASOS_SIDOC[indice]

        self.lbl_titulo.config(text=paso["titulo"])
        self.lbl_texto.config(text=paso["texto"])

        # Cargar imagen
        if "imagen" in paso:
            foto = self.cargar_imagen(paso["imagen"])
            if foto:
                self.lbl_imagen.config(image=foto)
                self.lbl_imagen.image = foto  # Mantener referencia
            else:
                self.lbl_imagen.config(image="")
        else:
            self.lbl_imagen.config(image="")

        # Actualizar progreso
        self.lbl_progreso.config(text=f"Paso {indice + 1} de {len(PASOS_SIDOC)}")

        # Actualizar botones
        self.btn_anterior.config(state="normal" if indice > 0 else "disabled")
        if indice < len(PASOS_SIDOC) - 1:
            self.btn_siguiente.config(text="Siguiente →")
        else:
            self.btn_siguiente.config(text="Finalizar")

    def anterior(self):
        """Navegar al paso anterior."""
        if self.paso_actual > 0:
            self.mostrar_paso(self.paso_actual - 1)

    def siguiente(self):
        """Navegar al siguiente paso o cerrar."""
        if self.paso_actual < len(PASOS_SIDOC) - 1:
            self.mostrar_paso(self.paso_actual + 1)
        else:
            # Guardar preferencia y cerrar
            if self.var_no_mostrar.get():
                guardar_mostrar_ayuda_inicio(False)
            self.destroy()


def mostrar_ayuda(padre):
    """Muestra la ventana de ayuda modal."""
    VentanaAyuda(padre)
