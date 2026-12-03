"""
Script para procesar el archivo 'exel de prueba.xlsx' con el extractor DeepSeek
"""
import os
import sys

# Importar el extractor
from extractor_deepseek_api import ExtractorDeepSeekAPI

def main():
    print("=" * 80)
    print("🏭 PROCESADOR DE ARCHIVO DE PRUEBA - MANUELITA AUTOMATIZACIÓN")
    print("=" * 80)
    
    # Ruta al archivo de prueba
    archivo_prueba = "exel de prueba.xlsx"
    
    if not os.path.exists(archivo_prueba):
        print(f"❌ ERROR: No se encuentra el archivo '{archivo_prueba}'")
        print(f"   Ubicación esperada: {os.path.abspath(archivo_prueba)}")
        return 1
    
    print(f"\n✅ Archivo encontrado: {archivo_prueba}")
    print(f"   Ruta completa: {os.path.abspath(archivo_prueba)}")
    
    # Crear instancia del extractor
    print("\n🔧 Inicializando extractor DeepSeek API...")
    extractor = ExtractorDeepSeekAPI()
    
    # Configurar driver
    print("\n🌐 Configurando navegador...")
    if not extractor.configurar_driver():
        print("❌ ERROR: No se pudo configurar el driver")
        return 1
    
    print("✅ Navegador configurado correctamente")
    
    # Hacer login
    print("\n🔑 Iniciando sesión en el portal...")
    if not extractor.login():
        print("❌ ERROR: No se pudo hacer login")
        return 1
    
    print("✅ Login exitoso")
    
    # Procesar el archivo de prueba
    print(f"\n🚀 Procesando archivo de prueba: {archivo_prueba}")
    print("-" * 80)
    
    try:
        resultado = extractor.procesar_con_deepseek(archivo_prueba)
        
        if resultado:
            print("\n" + "=" * 80)
            print("✅ PROCESAMIENTO COMPLETADO EXITOSAMENTE")
            print("=" * 80)
            print(f"\n📄 Revisa el archivo de resultados generado en la carpeta actual")
            print(f"   Busca archivos con nombre: resultado_deepseek_*.xlsx")
            return 0
        else:
            print("\n" + "=" * 80)
            print("⚠️ PROCESAMIENTO COMPLETADO CON ADVERTENCIAS")
            print("=" * 80)
            return 0
            
    except Exception as e:
        print("\n" + "=" * 80)
        print("❌ ERROR DURANTE EL PROCESAMIENTO")
        print("=" * 80)
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        # Cerrar el navegador
        if extractor.driver:
            print("\n🔒 Cerrando navegador...")
            extractor.driver.quit()
            print("✅ Navegador cerrado")

if __name__ == "__main__":
    exit_code = main()
    print("\n" + "=" * 80)
    print("🏭 Manuelita Automatización - Sistema Automatizado")
    print("=" * 80)
    input("\nPresione Enter para salir...")
    sys.exit(exit_code)
