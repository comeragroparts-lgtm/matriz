"""
Script de diagnóstico para procesos que no se pudieron extraer
"""
import sys
from extractor_multiitem import ExtractorMultiItem

def diagnosticar_proceso(numero_proceso):
    print(f"=" * 70)
    print(f"DIAGNÓSTICO DEL PROCESO: {numero_proceso}")
    print(f"=" * 70)
    
    extractor = ExtractorMultiItem()
    
    # Configurar y hacer login
    print("\n[1/4] Configurando navegador...")
    if not extractor.configurar_driver():
        print("❌ ERROR: No se pudo configurar el navegador")
        return
    
    print("\n[2/4] Iniciando sesión...")
    if not extractor.login():
        print("❌ ERROR: No se pudo hacer login")
        return
    
    print(f"\n[3/4] Buscando proceso {numero_proceso} en el portal...")
    if not extractor.buscar_proceso_en_tabla(numero_proceso):
        print(f"❌ ERROR: No se encontró el proceso {numero_proceso} en la tabla")
        extractor.driver.quit()
        return
    
    print(f"\n[4/4] Navegando al detalle del proceso...")
    if not extractor.navegar_a_detalle(numero_proceso):
        print(f"❌ ERROR: No se pudo navegar al detalle")
        extractor.driver.quit()
        return
    
    print(f"\n✅ Proceso encontrado. Extrayendo datos...")
    
    # Verificar si es multi-item
    hay_oatgrid = extractor._hay_oatgrid(espera=5)
    
    if hay_oatgrid:
        print("📊 Tabla tipo: MULTI-ITEM (oatgrid)")
        items = []
        pag = 1
        while True:
            print(f"   Leyendo página {pag}...")
            items_pag = extractor._leer_pagina()
            if not items_pag:
                break
            items.extend(items_pag)
            print(f"   Items en página {pag}: {len(items_pag)}")
            if not extractor._siguiente_pagina():
                break
            pag += 1
        
        print(f"\n📋 Total items encontrados: {len(items)}")
        for i, item in enumerate(items, 1):
            print(f"   {i}. Código: {item.get('codigo')}, "
                  f"Cant: {item.get('cantidad')} {item.get('und_medida')}, "
                  f"Nombre: {item.get('nombre', '')[:40]}...")
    else:
        print("📊 Tabla tipo: SINGLE-ITEM (Gridauxarticulos)")
        datos = extractor.extraer_datos_gridauxarticulos()
        if datos:
            print(f"   Código: {datos.get('codigo')}")
            print(f"   Cantidad: {datos.get('cantidad')} {datos.get('und_medida')}")
            print(f"   Descripción: {datos.get('descripcion_larga', '')[:60]}...")
        else:
            print("   ❌ No se pudieron extraer datos de la tabla")
    
    print(f"\n{'=' * 70}")
    print("DIAGNÓSTICO COMPLETADO")
    print(f"{'=' * 70}")
    
    extractor.driver.quit()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python diagnosticar_proceso.py <numero_proceso>")
        print("Ejemplo: python diagnosticar_proceso.py 30958")
        sys.exit(1)
    
    numero = sys.argv[1]
    diagnosticar_proceso(numero)
