"""
Descarga Riopaila - Aplicación de Gestión de Procesos
Versión: 1.0.0
Autor: AGROPARTS
Descripción: Sistema de descarga y gestión de procesos de Riopaila con integración CRM
"""

import sys
import os
import traceback

# Agregar el directorio src al path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == "__main__":
    try:
        # Importar la aplicación principal
        from interfaz_procesos import App
        
        app = App()
        app.mainloop()
    except Exception as e:
        # Mostrar error en un mensaje
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error al iniciar", f"Error: {str(e)}\n\n{traceback.format_exc()}")
        root.destroy()

