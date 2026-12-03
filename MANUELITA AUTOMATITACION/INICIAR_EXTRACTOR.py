#!/usr/bin/env python3
"""
Script de inicio para el Extractor de Datos - Manuelita Automatitación
Autor: Sistema Automatizado
Versión: 1.0
"""

import sys
import os
import subprocess
from pathlib import Path

def verificar_python():
    """Verificar que Python esté instalado correctamente"""
    try:
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            print("❌ ERROR: Se requiere Python 3.8 o superior")
            print(f"   Versión actual: {version.major}.{version.minor}.{version.micro}")
            return False
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
        return True
    except Exception as e:
        print(f"❌ ERROR al verificar Python: {e}")
        return False

def verificar_dependencias():
    """Verificar e instalar dependencias necesarias"""
    dependencias = {
        'pandas': 'Para manejo de datos y archivos Excel',
        'openpyxl': 'Para lectura/escritura de archivos Excel',
        'selenium': 'Para automatización web',
        'requests': 'Para llamadas a API'
    }
    
    dependencias_faltantes = []
    
    print("\n🔍 Verificando dependencias...")
    
    for paquete, descripcion in dependencias.items():
        try:
            __import__(paquete)
            print(f"✅ {paquete} - Instalado")
        except ImportError:
            print(f"❌ {paquete} - Faltante")
            dependencias_faltantes.append(paquete)
    
    if dependencias_faltantes:
        print(f"\n⚠️  Faltan {len(dependencias_faltantes)} dependencias:")
        for paquete in dependencias_faltantes:
            print(f"   • {paquete}: {dependencias[paquete]}")
        
        respuesta = input("\n¿Desea instalar las dependencias faltantes? (s/n): ").lower().strip()
        if respuesta == 's':
            print("\n📦 Instalando dependencias...")
            for paquete in dependencias_faltantes:
                try:
                    print(f"   Instalando {paquete}...")
                    subprocess.check_call([sys.executable, '-m', 'pip', 'install', paquete])
                    print(f"✅ {paquete} instalado correctamente")
                except subprocess.CalledProcessError:
                    print(f"❌ Error al instalar {paquete}")
                    print("   Por favor, instálelo manualmente con:")
                    print(f"   python -m pip install {paquete}")
                    return False
            print("✅ Todas las dependencias han sido instaladas")
        else:
            print("❌ No se pueden continuar sin las dependencias faltantes")
            return False
    
    return True

def verificar_archivos():
    """Verificar que los archivos necesarios existan"""
    archivos_requeridos = [
        'extractor_deepseek_api.py',
        'interfaz_manuelita_azul_blanco.py',
        'configuracion.json'
    ]
    
    print("\n📁 Verificando archivos necesarios...")
    
    for archivo in archivos_requeridos:
        if os.path.exists(archivo):
            print(f"✅ {archivo}")
        else:
            print(f"❌ {archivo} - ARCHIVO FALTANTE")
            return False
    
    return True

def crear_carpetas():
    """Crear carpetas necesarias si no existen"""
    carpetas = ['descargas', 'logs', 'temp']
    
    print("\n📂 Verificando carpetas...")
    
    for carpeta in carpetas:
        if not os.path.exists(carpeta):
            try:
                os.makedirs(carpeta)
                print(f"✅ Carpeta '{carpeta}' creada")
            except Exception as e:
                print(f"❌ Error al crear carpeta '{carpeta}': {e}")
                return False
        else:
            print(f"✅ Carpeta '{carpeta}' existe")
    
    return True

def mostrar_banner():
    """Mostrar banner de bienvenida"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🏭 EXTRACTOR DE DATOS - MANUELITA AUTOMATITACIÓN          ║
║                                                              ║
║    Sistema automatizado para extracción de datos del portal   ║
║    de proveedores con tecnología DeepSeek API                 ║
║                                                              ║
║    Versión: 1.0                                             ║
║    Autor: Sistema Automatizado                               ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def mostrar_menu():
    """Mostrar menú de opciones"""
    print("\n📋 MENÚ DE OPCIONES:")
    print("1. 🚀 Iniciar Interfaz Corporativa")
    print("2. 🔧 Ejutar Extractor en Modo Consola")
    print("3. 📊 Validar Último Resultado")
    print("4. 📁 Abrir Carpeta de Trabajo")
    print("5. ❓ Ayuda y Documentación")
    print("6. 🚪 Salir")
    
    while True:
        try:
            opcion = input("\nSeleccione una opción (1-6): ").strip()
            if opcion in ['1', '2', '3', '4', '5', '6']:
                return opcion
            else:
                print("❌ Opción no válida. Por favor, seleccione 1-6.")
        except KeyboardInterrupt:
            print("\n\n👋 Saliendo del programa...")
            return '6'

def ejecutar_opcion(opcion):
    """Ejecutar la opción seleccionada"""
    if opcion == '1':
        print("\n🚀 Iniciando Interfaz Corporativa...")
        try:
            from interfaz_manuelita_azul_blanco import main as main_interfaz
            main_interfaz()
        except Exception as e:
            print(f"❌ Error al iniciar la interfaz: {e}")
            print("   Asegúrese de que todas las dependencias estén instaladas")
    
    elif opcion == '2':
        print("\n🔧 Ejecutando Extractor en Modo Consola...")
        try:
            from extractor_deepseek_api import main as main_extractor
            main_extractor()
        except Exception as e:
            print(f"❌ Error al ejecutar el extractor: {e}")
    
    elif opcion == '3':
        print("\n📊 Validando Último Resultado...")
        try:
            from validar_requisitos import validar_requisitos
            validar_requisitos()
        except Exception as e:
            print(f"❌ Error al validar resultados: {e}")
    
    elif opcion == '4':
        print("\n📁 Abriendo carpeta de trabajo...")
        try:
            carpeta_actual = os.getcwd()
            if os.name == 'nt':  # Windows
                os.startfile(carpeta_actual)
            elif os.name == 'posix':  # macOS/Linux
                subprocess.run(['open', carpeta_actual] if sys.platform == 'darwin' else ['xdg-open', carpeta_actual])
            print(f"✅ Carpeta abierta: {carpeta_actual}")
        except Exception as e:
            print(f"❌ Error al abrir carpeta: {e}")
    
    elif opcion == '5':
        mostrar_ayuda()
    
    elif opcion == '6':
        print("\n👋 ¡Gracias por usar el Extractor de Datos!")
        print("   Manuelita Automatitación - Sistema Automatizado")
        return False
    
    return True

def mostrar_ayuda():
    """Mostrar ayuda y documentación"""
    ayuda = """
📚 AYUDA Y DOCUMENTACIÓN

🔧 MODO DE USO:
1. Interfaz Corporativa: Opción recomendada para usuarios generales
   - Proporciona una interfaz gráfica intuitiva
   - Permite configurar opciones fácilmente
   - Muestra progreso en tiempo real
   - Genera reportes automáticamente

2. Modo Consola: Para usuarios avanzados
   - Ejecución directa sin interfaz gráfica
   - Mayor control sobre el proceso
   - Ideal para automatización

📋 CARACTERÍSTICAS PRINCIPALES:
✅ Descarga automática de Excel del portal
✅ Extracción de cantidades, códigos y descripciones
✅ Uso de DeepSeek API para análisis avanzado
✅ Generación de reportes en Excel y HTML
✅ Manejo inteligente de errores
✅ Historial de extracciones

⚙️ CONFIGURACIÓN:
- Archivo: configuracion.json
- Puede modificar la API key y otras opciones
- Los cambios se aplican automáticamente

🐛 SOLUCIÓN DE PROBLEMAS:
1. Si falla la descarga de Excel: Verifique conexión a internet
2. Si hay errores de Selenium: Asegúrese que Chrome esté instalado
3. Si falla DeepSeek API: Verifique la API key en configuración.json

📞 SOPORTE:
- Para problemas técnicos, consulte los logs generados
- Los archivos de resultados se guardan con formato: resultado_deepseek_YYYYMMDD_HHMMSS.xlsx
- Los logs detallados se muestran en la interfaz corporativa

🔐 SEGURIDAD:
- La API key se almacena localmente en configuración.json
- Las credenciales del portal se cifran en el extractor
- No se comparten datos con servicios externos no autorizados
"""
    print(ayuda)
    input("\nPresione Enter para continuar...")

def main():
    """Función principal del script de inicio"""
    try:
        # Limpiar pantalla
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Mostrar banner
        mostrar_banner()
        
        # Verificaciones iniciales
        if not verificar_python():
            input("\nPresione Enter para salir...")
            return
        
        if not verificar_dependencias():
            input("\nPresione Enter para salir...")
            return
        
        if not verificar_archivos():
            print("\n❌ Faltan archivos necesarios. Asegúrese de que:")
            print("   - extractor_deepseek_api.py")
            print("   - interfaz_corporativa_extractor.py")
            print("   - configuracion.json")
            input("\nPresione Enter para salir...")
            return
        
        if not crear_carpetas():
            input("\nPresione Enter para salir...")
            return
        
        # Bucle principal del menú
        while True:
            opcion = mostrar_menu()
            if not ejecutar_opcion(opcion):
                break
            
            if opcion != '6':
                input("\nPresione Enter para continuar...")
                os.system('cls' if os.name == 'nt' else 'clear')
                mostrar_banner()
    
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        print("   Por favor, contacte al soporte técnico")
        input("\nPresione Enter para salir...")

if __name__ == "__main__":
    main()
