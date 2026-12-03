"""
🚀 LAUNCHER - Sistema Matriz AGROPARTS
Punto de entrada principal para ejecución en desarrollo
"""
import sys
from pathlib import Path

# Agregar src/ al path
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

# Importar y ejecutar interfaz matriz
from interfaz_matriz import main

if __name__ == "__main__":
    main()
