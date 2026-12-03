import os
import shutil

# Crear estructura de carpetas
carpetas = ['src', 'assets', 'docs', 'config', 'data']
for carpeta in carpetas:
    os.makedirs(carpeta, exist_ok=True)
    print(f"✅ Carpeta creada: {carpeta}")

# Mover archivos a sus ubicaciones apropiadas
movimientos = {
    # Código fuente a src/
    'interfaz_procesos.py': 'src/',
    'controller.py': 'src/',
    'view.py': 'src/',
    'crear_oportunidad.py': 'src/',
    'diagnostico_riopaila.py': 'src/',
    
    # Assets (imágenes, iconos)
    'dddddd.PNG': 'assets/',
    'dddddd.ico': 'assets/',
    
    # Documentación
    'CREDENCIALES.md': 'docs/',
    'CCore2 - WS Especificaciones Core App 1 (1).pdf': 'docs/',
    
    # Data (descargas se queda como está)
}

for origen, destino in movimientos.items():
    if os.path.exists(origen):
        try:
            shutil.copy2(origen, destino)
            print(f"✅ Copiado: {origen} -> {destino}")
        except Exception as e:
            print(f"⚠️ Error copiando {origen}: {e}")

print("\n✅ Estructura de proyecto creada exitosamente!")
