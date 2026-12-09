"""Guía interactiva paso a paso para SUPLOS basada en el manual oficial."""
import json
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

BASE_DIR = Path(__file__).resolve().parent
CARPETA_INSTRUCTIVO = BASE_DIR.parent.parent / "assets" / "images" / "instructivo suplos"
CONFIG_AYUDA = BASE_DIR / "config_ayuda.json"

PASOS_SUPLOS = [
    {
        "titulo": "1. Cargar plano de SUPLOS",
        "texto": (
            "Para comenzar a generar formatos comerciales:\n\n"
            "• Haz clic en 'Cargar plano (Word)' y selecciona el archivo .docx que descargaste de SUPLOS.\n"
            "• También puedes pegar el contenido del plano copiado usando 'Cargar Texto Pegado'.\n\n"
            "El sistema extraerá automáticamente todos los procesos del plano."
        ),
        "imagen": "d08a2365-6ee1-4b56-a7e4-e45f4af4a38d.png",
    },
    {
        "titulo": "2. Verificar procesos extraídos",
        "texto": (
            "Una vez cargado el plano:\n\n"
            "1. Los procesos aparecerán listados en la tabla central.\n"
            "2. Verifica que los datos sean correctos:\n"
            "   - Número de proceso\n"
            "   - Nombre del proceso\n"
            "   - Cliente\n"
            "   - Comprador\n"
            "   - Fecha límite\n\n"
            "Si algún dato es incorrecto, puedes eliminarlo con 'Quitar planos'."
        ),
        "imagen": "d08a2365-6ee1-4b56-a7e4-e45f4af4a38d.png",
    },
    {
        "titulo": "3. Generar formatos comerciales",
        "texto": (
            "Para generar los documentos:\n\n"
            "1. Asegúrate de que la plantilla esté cargada (aparece en la parte superior).\n"
            "2. Haz clic en 'Generar Formato'.\n"
            "3. El sistema creará un documento Word por cada proceso.\n\n"
            "Los formatos se guardan en la carpeta 'formatos' con el nombre:\n"
            "'Formato comercial - [No. proceso].docx'\n\n"
            "Puedes abrir la carpeta con el botón 'Abrir carpeta de formatos'."
        ),
        "imagen": "d08a2365-6ee1-4b56-a7e4-e45f4af4a38d.png",
    },
    {
        "titulo": "4. Revisar y abrir formatos generados",
        "texto": (
            "Después de generar:\n\n"
            "• Los formatos nuevos aparecerán marcados en la tabla.\n"
            "• Haz doble clic en cualquier proceso para abrir su formato Word.\n"
            "• Usa 'Abrir último reporte' para ver el detalle de la generación.\n\n"
            "Revisa cada formato antes de enviar para asegurarte de que toda la información sea correcta."
        ),
        "imagen": "d08a2365-6ee1-4b56-a7e4-e45f4af4a38d.png",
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
        self.title("Modo Ayuda - SUPLOS")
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
        if indice < 0 or indice >= len(PASOS_SUPLOS):
            return

        self.paso_actual = indice
        paso = PASOS_SUPLOS[indice]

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
        self.lbl_progreso.config(text=f"Paso {indice + 1} de {len(PASOS_SUPLOS)}")

        # Actualizar botones
        self.btn_anterior.config(state="normal" if indice > 0 else "disabled")
        if indice < len(PASOS_SUPLOS) - 1:
            self.btn_siguiente.config(text="Siguiente →")
        else:
            self.btn_siguiente.config(text="Finalizar")

    def anterior(self):
        """Navegar al paso anterior."""
        if self.paso_actual > 0:
            self.mostrar_paso(self.paso_actual - 1)

    def siguiente(self):
        """Navegar al siguiente paso o cerrar."""
        if self.paso_actual < len(PASOS_SUPLOS) - 1:
            self.mostrar_paso(self.paso_actual + 1)
        else:
            # Guardar preferencia y cerrar
            if self.var_no_mostrar.get():
                guardar_mostrar_ayuda_inicio(False)
            self.destroy()


def mostrar_ayuda(padre):
    """Muestra la ventana de ayuda modal."""
    VentanaAyuda(padre)
