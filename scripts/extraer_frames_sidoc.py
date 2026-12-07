"""
Extrae frames del video generador_descargas_sidoc.mp4 para pantalla de carga
Usa moviepy para extraer frames
"""
from pathlib import Path

# Rutas
BASE_DIR = Path(__file__).resolve().parent.parent
VIDEO_PATH = BASE_DIR / "assets" / "images" / "generador_descargas_sidoc.mp4"
OUTPUT_DIR = BASE_DIR / "assets" / "images" / "pantalla_carga_sidoc"

# Crear carpeta de salida
OUTPUT_DIR.mkdir(exist_ok=True)

print(f"📹 Extrayendo frames de: {VIDEO_PATH}")
print(f"📂 Guardando en: {OUTPUT_DIR}")

try:
    from moviepy.editor import VideoFileClip
    import numpy as np
    from PIL import Image
    
    # Cargar video
    clip = VideoFileClip(str(VIDEO_PATH))
    duracion = clip.duration
    fps = clip.fps
    
    print(f"   Duración: {duracion:.2f} segundos")
    print(f"   FPS: {fps}")
    
    # Extraer 60 frames equidistantes
    target_frames = 60
    times = np.linspace(0, duracion - 0.1, target_frames)
    
    for i, t in enumerate(times, start=1):
        frame = clip.get_frame(t)
        # Convertir de RGB a PIL Image
        img = Image.fromarray(frame)
        output_path = OUTPUT_DIR / f"f{i:04d}.jpg"
        img.save(output_path, 'JPEG', quality=85)
        
        if i % 10 == 0:
            print(f"   ✅ {i}/{target_frames} frames extraídos")
    
    clip.close()
    print(f"\n✅ Extracción completa: {target_frames} frames guardados")
    
except ImportError:
    print("❌ Error: moviepy no está instalado")
    print("   Instalando moviepy...")
    import subprocess
    subprocess.check_call(["pip", "install", "moviepy"])
    print("   ✅ moviepy instalado. Ejecuta el script nuevamente")
except Exception as e:
    print(f"❌ Error: {e}")
