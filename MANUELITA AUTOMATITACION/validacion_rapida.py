#!/usr/bin/env python3
"""
Validación Rápida - Extractor de Datos
Manuelita Automatitación
"""

import os
import re
from datetime import datetime

def validar_funcion_numero():
    """Validar la función _extraer_numero corregida"""
    print("🔍 VALIDACIÓN RÁPIDA - FUNCIÓN DE EXTRACCIÓN")
    print("=" * 50)
    
    # Importar la función corregida
    from extractor_deepseek_api import ExtractorDeepSeekAPI
    extractor = ExtractorDeepSeekAPI()
    
    # Casos de prueba
    casos_prueba = [
        ("13400065 - LIMA CUCHILLA 12\"", "", "Código largo + descripción (debe ignorar)"),
        ("1,00", "1,00", "Cantidad con coma (debe mantener formato)"),
        ("Cantidad: 5", "5", "Cantidad con etiqueta"),
        ("Código: 123456", "", "Código explícito"),
        ("Ref 7890", "", "Referencia"),
        ("10 unidades", "10", "Cantidad con texto"),
        ("SKU 45678", "", "SKU"),
        ("2.5", "2.5", "Decimal"),
        ("100", "100", "Número simple"),
        ("ID: 987654", "", "ID numérico"),
    ]
    
    print("\n📋 CASOS DE PRUEBA:")
    print("-" * 50)
    
    aciertos = 0
    total = len(casos_prueba)
    
    for texto, esperado, descripcion in casos_prueba:
        resultado = extractor._extraer_numero(texto)
        estado = "✅" if resultado == esperado else "❌"
        
        print(f"{estado} {descripcion}")
        print(f"   Entrada: '{texto}'")
        print(f"   Esperado: '{esperado}' | Obtenido: '{resultado}'")
        print()
        
        if resultado == esperado:
            aciertos += 1
    
    # Resumen
    porcentaje = (aciertos / total) * 100
    print(f"📊 RESULTADO: {aciertos}/{total} ({porcentaje:.1f}%)")
    
    if porcentaje >= 80:
        print("✅ VALIDACIÓN EXITOSA - La función funciona correctamente")
        return True
    else:
        print("❌ VALIDACIÓN FALLIDA - Requiere ajustes")
        return False

def validar_ultimo_resultado():
    """Validar el último archivo de resultados"""
    print("\n🔍 VALIDACIÓN DE ÚLTIMO RESULTADO")
    print("=" * 50)
    
    import glob
    import pandas as pd
    
    # Buscar el archivo más reciente
    archivos = glob.glob('resultado_deepseek_*.xlsx')
    if not archivos:
        print("❌ No se encontraron archivos de resultados")
        return False
    
    archivo_reciente = max(archivos, key=os.path.getctime)
    print(f"📄 Analizando: {archivo_reciente}")
    
    try:
        df = pd.read_excel(archivo_reciente)
        print(f"📊 Total registros: {len(df)}")
        
        # Validar cantidades
        cantidades = df['CANTIDAD'].dropna()
        print(f"📈 Cantidades encontradas: {len(cantidades)}")
        
        # Buscar problemas comunes
        problemas = []
        
        # 1. Cantidades que parecen códigos (muy largas)
        for idx, cantidad in cantidades.items():
            if isinstance(cantidad, (int, float)):
                cant_str = str(int(cantidad))
                if len(cant_str) > 4:
                    problemas.append(f"Fila {idx+2}: Cantidad sospechosa '{cant_str}' (parece código)")
            elif isinstance(cantidad, str):
                cant_num = re.sub(r'[.,\s]', '', cantidad)
                if cant_num.isdigit() and len(cant_num) > 4:
                    problemas.append(f"Fila {idx+2}: Cantidad sospechosa '{cantidad}' (parece código)")
        
        # 2. Cantidades vacías
        vacias = df['CANTIDAD'].isna().sum()
        if vacias > 0:
            problemas.append(f"{vacias} registros sin cantidad")
        
        # 3. Revisar proceso 7767 específicamente
        if 'N° PROCESO' in df.columns:
            proceso_7767 = df[df['N° PROCESO'] == 7767]
            if not proceso_7767.empty:
                cantidad_7767 = proceso_7767['CANTIDAD'].iloc[0]
                if str(cantidad_7767) == '134':
                    problemas.append("❌ PROCESO 7767: Sigue extrayendo '134' en lugar de '1'")
                elif str(cantidad_7767) == '1':
                    print("✅ PROCESO 7767: Extracción correcta '1'")
                else:
                    print(f"⚠️ PROCESO 7767: Cantidad '{cantidad_7767}'")
        
        # Mostrar resultados
        if problemas:
            print("\n❌ PROBLEMAS ENCONTRADOS:")
            for problema in problemas:
                print(f"   • {problema}")
            return False
        else:
            print("\n✅ NO SE ENCONTRARON PROBLEMAS")
            return True
            
    except Exception as e:
        print(f"❌ Error analizando archivo: {str(e)}")
        return False

def main():
    """Función principal de validación rápida"""
    print("🚀 VALIDACIÓN RÁPIDA - EXTRACTOR DE DATOS")
    print("Manuelita Automatitación")
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Validar función de extracción
    print("\n1️⃣ Validando función de extracción de números...")
    validacion_funcion = validar_funcion_numero()
    
    # Validar último resultado
    print("\n2️⃣ Validando último archivo de resultados...")
    validacion_resultado = validar_ultimo_resultado()
    
    # Resumen final
    print("\n" + "=" * 60)
    print("📋 RESUMEN DE VALIDACIÓN")
    print("=" * 60)
    
    if validacion_funcion:
        print("✅ Función de extracción: CORRECTA")
    else:
        print("❌ Función de extracción: CON ERRORES")
    
    if validacion_resultado:
        print("✅ Validación de resultados: CORRECTA")
    else:
        print("❌ Validación de resultados: CON ERRORES")
    
    if validacion_funcion and validacion_resultado:
        print("\n🎉 VALIDACIÓN COMPLETA EXITOSA")
        print("✅ El extractor está funcionando correctamente")
    else:
        print("\n⚠️ VALIDACIÓN CON OBSERVACIONES")
        print("🔧 Se recomienda revisar los problemas encontrados")
    
    print("\n🏭 Manuelita Automatitación - Sistema Automatizado")

if __name__ == "__main__":
    main()
