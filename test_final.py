# -*- coding: utf-8 -*-
"""
TEST FINAL: Validar que el actualizador funciona de principio a fin
"""
import sys

print("="*70)
print("TEST FINAL: ACTUALIZACION COMPLETA")
print("="*70)

try:
    from actualizador_matriz import ActualizadorMatriz
    
    print("\n1. Creando actualizador...")
    act = ActualizadorMatriz()
    
    print("2. Verificando actualizaciones...")
    hay_actualizaciones = act.verificar_actualizaciones()
    
    print(f"\n3. Resultado:")
    print(f"   - Hay actualizaciones: {hay_actualizaciones}")
    print(f"   - Cantidad: {len(act.actualizaciones_disponibles)}")
    
    if hay_actualizaciones:
        print("\n4. Actualizaciones disponibles:")
        for upd in act.actualizaciones_disponibles:
            print(f"   - {upd['nombre']}: v{upd['v_actual']} -> v{upd['v_nueva']}")
        
        print("\n5. PROBANDO DESCARGA...")
        modulo_test = act.actualizaciones_disponibles[0]['modulo']
        print(f"   Descargando: {modulo_test}")
        
        exito = act.descargar_modulo(modulo_test)
        print(f"   Descarga exitosa: {exito}")
        
        if exito:
            print("\n6. PROBANDO APLICACION...")
            exito_aplicar = act.aplicar_actualizacion(modulo_test)
            print(f"   Aplicacion exitosa: {exito_aplicar}")
            
            if exito_aplicar:
                print("\n" + "="*70)
                print("EXITO TOTAL!")
                print("="*70)
                print("\nEl sistema de actualizacion funciona correctamente:")
                print("  [OK] Detecta nuevas versiones")
                print("  [OK] Descarga archivos desde GitHub")
                print("  [OK] Aplica actualizaciones localmente")
                print("\nAhora prueba desde la interfaz matriz:")
                print("  1. Abre interfaz_matriz.py")
                print("  2. Click en 'Actualizar Sistema'")
                print("  3. Deberias ver la actualizacion disponible")
                print("  4. Selecciona y actualiza")
                print("  5. Verifica que la version cambia")
                print("="*70)
            else:
                print("\n[X] Error al aplicar actualizacion")
        else:
            print("\n[X] Error al descargar modulo")
    else:
        print("\n[i] No hay actualizaciones disponibles")
        print("    Esto puede ser porque:")
        print("    1. Ya estas en la ultima version")
        print("    2. GitHub aun no tiene la version 1.4.1")
        print("\n    Espera 1-2 minutos y vuelve a intentar")
        
except Exception as e:
    import traceback
    print("\n[X] ERROR:")
    traceback.print_exc()
    sys.exit(1)
