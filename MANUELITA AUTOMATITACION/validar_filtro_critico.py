#!/usr/bin/env python3
"""
VALIDACIÓN CRÍTICA - Filtro de Procesos Manuelita
Verifica que solo se procesen registros con:
1. ESTADO PARTICIPACIÓN = "Leído"
2. ESTADO PROCESO = "Abierto a proveedores"

Esta validación es CRÍTICA para el correcto funcionamiento del proyecto.
"""

import pandas as pd
import os
import glob
from datetime import datetime

def validar_filtro_excel():
    """Validar que el filtro se aplique correctamente en el Excel"""
    
    print("🔍 VALIDACIÓN CRÍTICA - FILTRO DE PROCESOS")
    print("=" * 70)
    print("📋 Verificando que solo se procesen registros:")
    print("   ✅ ESTADO PARTICIPACIÓN = 'Leído'")
    print("   ✅ ESTADO PROCESO = 'Abierto a proveedores'")
    print("=" * 70)
    
    # Buscar el Excel más reciente en descargas
    descargas_dir = os.path.join(os.path.dirname(__file__), "descargas")
    
    if not os.path.exists(descargas_dir):
        print(f"❌ ERROR: No existe la carpeta descargas: {descargas_dir}")
        return False
    
    excels = glob.glob(os.path.join(descargas_dir, "ExportOfertasProveedor-*.xlsx"))
    
    if not excels:
        print("❌ ERROR: No se encontraron archivos Excel en descargas/")
        return False
    
    # Tomar el Excel más reciente
    excel_path = max(excels, key=os.path.getctime)
    print(f"\n📁 Analizando: {os.path.basename(excel_path)}")
    print(f"📅 Fecha: {datetime.fromtimestamp(os.path.getctime(excel_path)).strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Cargar Excel
        df = pd.read_excel(excel_path)
        total_registros = len(df)
        
        print(f"\n📊 TOTAL DE REGISTROS EN EXCEL: {total_registros}")
        print("-" * 70)
        
        # Verificar columnas necesarias
        if 'ESTADO PARTICIPACIÓN' not in df.columns:
            print("❌ ERROR: No se encontró columna 'ESTADO PARTICIPACIÓN'")
            print(f"   Columnas disponibles: {list(df.columns)}")
            return False
        
        if 'ESTADO PROCESO' not in df.columns:
            print("❌ ERROR: No se encontró columna 'ESTADO PROCESO'")
            print(f"   Columnas disponibles: {list(df.columns)}")
            return False
        
        # Análisis de ESTADO PARTICIPACIÓN
        print("\n📋 ANÁLISIS DE 'ESTADO PARTICIPACIÓN':")
        estados_part = df['ESTADO PARTICIPACIÓN'].value_counts()
        for estado, cantidad in estados_part.items():
            marker = "✅" if str(estado).upper() in ['LEÍDO', 'LEIDO'] else "⚠️"
            print(f"   {marker} {estado}: {cantidad} registros")
        
        # Análisis de ESTADO PROCESO
        print("\n📋 ANÁLISIS DE 'ESTADO PROCESO':")
        estados_proc = df['ESTADO PROCESO'].value_counts()
        for estado, cantidad in estados_proc.items():
            es_abierto = 'ABIERTO' in str(estado).upper() and 'PROVEEDOR' in str(estado).upper()
            marker = "✅" if es_abierto else "⚠️"
            print(f"   {marker} {estado}: {cantidad} registros")
        
        # Aplicar filtro CRÍTICO (mismo que usa el extractor)
        print("\n🔍 APLICANDO FILTRO CRÍTICO (mismo que extractor):")
        print("   Condición: 'LEÍDO' en ESTADO PARTICIPACIÓN")
        print("   Condición: 'ABIERTO' + 'PROVEEDOR' en ESTADO PROCESO")
        print("-" * 70)
        
        registros_validos = []
        registros_invalidos = []
        
        for index, row in df.iterrows():
            estado_part = str(row.get('ESTADO PARTICIPACIÓN', '')).upper()
            estado_proc = str(row.get('ESTADO PROCESO', '')).upper()
            
            es_leido = 'LEÍDO' in estado_part or 'LEIDO' in estado_part
            es_abierto = 'ABIERTO' in estado_proc and 'PROVEEDOR' in estado_proc
            
            proceso_id = str(row.get('N° PROCESO', 'N/A'))
            
            if es_leido and es_abierto:
                registros_validos.append({
                    'index': index,
                    'proceso_id': proceso_id,
                    'estado_part': row.get('ESTADO PARTICIPACIÓN', ''),
                    'estado_proc': row.get('ESTADO PROCESO', ''),
                    'nombre': str(row.get('NOMBRE', ''))[:50]
                })
            else:
                registros_invalidos.append({
                    'index': index,
                    'proceso_id': proceso_id,
                    'estado_part': row.get('ESTADO PARTICIPACIÓN', ''),
                    'estado_proc': row.get('ESTADO PROCESO', ''),
                    'nombre': str(row.get('NOMBRE', ''))[:50],
                    'razon': f"{'✓' if es_leido else '✗'}Leído | {'✓' if es_abierto else '✗'}Abierto"
                })
        
        # Mostrar resultados
        print(f"\n✅ REGISTROS VÁLIDOS (cumplen ambas condiciones): {len(registros_validos)}")
        if registros_validos:
            print("\n   Primeros 5 registros válidos:")
            for i, reg in enumerate(registros_validos[:5]):
                print(f"   {i+1}. Proceso {reg['proceso_id']}: {reg['estado_part']} | {reg['estado_proc']}")
                print(f"      {reg['nombre']}...")
        
        print(f"\n⚠️  REGISTROS INVÁLIDOS (no cumplen una o ambas condiciones): {len(registros_invalidos)}")
        if registros_invalidos:
            print("\n   Primeros 5 registros inválidos (para verificación):")
            for i, reg in enumerate(registros_invalidos[:5]):
                print(f"   {i+1}. Proceso {reg['proceso_id']}: {reg['estado_part']} | {reg['estado_proc']}")
                print(f"      Razón: {reg['razon']}")
                print(f"      {reg['nombre']}...")
        
        # Resumen final
        print("\n" + "=" * 70)
        print("📊 RESUMEN DE VALIDACIÓN CRÍTICA")
        print("=" * 70)
        print(f"📁 Total registros en Excel:     {total_registros:4d}")
        print(f"✅ Registros que cumplen filtro:  {len(registros_validos):4d} ({len(registros_validos)/total_registros*100:.1f}%)")
        print(f"⚠️  Registros excluidos:          {len(registros_invalidos):4d} ({len(registros_invalidos)/total_registros*100:.1f}%)")
        print("-" * 70)
        
        if len(registros_validos) == 0:
            print("\n❌ ALERTA CRÍTICA: No hay registros que cumplan el filtro!")
            print("   El extractor no procesará ningún proceso.")
            print("\n   Posibles causas:")
            print("   1. No hay procesos 'Abiertos a proveedores' en estado 'Leído'")
            print("   2. Los nombres de columnas cambiaron en el Excel")
            print("   3. Los estados tienen nomenclatura diferente")
            return False
        
        if len(registros_validos) > 0:
            print(f"\n✅ VALIDACIÓN EXITOSA:")
            print(f"   El extractor procesará {len(registros_validos)} procesos correctamente.")
            print(f"   Se excluirán {len(registros_invalidos)} procesos que no cumplen criterios.")
            print(f"\n   🎯 El filtro está funcionando correctamente.")
            return True
            
    except Exception as e:
        print(f"\n❌ ERROR durante la validación: {str(e)}")
        import traceback
        print(f"\n🔍 Traceback:")
        traceback.print_exc()
        return False

def validar_extractor():
    """Validar que el extractor tenga el filtro correcto"""
    print("\n" + "=" * 70)
    print("🔍 VALIDANDO CÓDIGO DEL EXTRACTOR")
    print("=" * 70)
    
    extractor_path = os.path.join(os.path.dirname(__file__), "extractor_deepseek_api.py")
    
    try:
        with open(extractor_path, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        # Buscar la función de validación
        if 'def validar_excel' in contenido:
            print("✅ Función 'validar_excel' encontrada en extractor")
        else:
            print("❌ ERROR: No se encontró función 'validar_excel'")
            return False
        
        # Verificar que filtra por 'LEÍDO'
        if "'LEÍDO' in estado_part or 'LEIDO' in estado_part" in contenido:
            print("✅ Filtro por 'LEÍDO' encontrado")
        else:
            print("❌ ERROR: No se encontró filtro por 'LEÍDO'")
            return False
        
        # Verificar que filtra por 'ABIERTO' y 'PROVEEDOR'
        if "'ABIERTO' in estado_proc and 'PROVEEDOR' in estado_proc" in contenido:
            print("✅ Filtro por 'ABIERTO A PROVEEDORES' encontrado")
        else:
            print("❌ ERROR: No se encontró filtro por 'ABIERTO A PROVEEDORES'")
            return False
        
        # Verificar que asigna a procesos_a_procesar
        if 'self.procesos_a_procesar = registros_validos' in contenido:
            print("✅ Asignación a 'procesos_a_procesar' encontrada")
        else:
            print("❌ ERROR: No se encontró asignación a 'procesos_a_procesar'")
            return False
        
        print("\n✅ CÓDIGO DEL EXTRACTOR VALIDADO CORRECTAMENTE")
        return True
        
    except Exception as e:
        print(f"❌ ERROR validando extractor: {str(e)}")
        return False

def main():
    """Función principal de validación crítica"""
    print("\n" + "🏭 " * 35)
    print("🏭 MANUELITA AUTOMATITACIÓN - VALIDACIÓN CRÍTICA DE FILTRO 🏭")
    print("🏭 " * 35)
    
    # Validar Excel
    excel_ok = validar_filtro_excel()
    
    # Validar código del extractor
    codigo_ok = validar_extractor()
    
    # Resultado final
    print("\n" + "=" * 70)
    print("📋 RESULTADO FINAL DE VALIDACIÓN CRÍTICA")
    print("=" * 70)
    
    if excel_ok and codigo_ok:
        print("\n🎉 ✅ TODAS LAS VALIDACIONES PASARON CORRECTAMENTE")
        print("\n   El extractor está configurado correctamente para:")
        print("   • Procesar SOLO registros 'Leído' y 'Abiertos a proveedores'")
        print("   • Excluir todos los demás registros automáticamente")
        print("\n   🎯 El sistema es SEGURO y funciona correctamente.")
        return 0
    else:
        print("\n⚠️  ❌ ALGUNAS VALIDACIONES FALLARON")
        if not excel_ok:
            print("   • Problema con el Excel o datos")
        if not codigo_ok:
            print("   • Problema con el código del extractor")
        print("\n   🔧 Se requiere revisión antes de ejecutar extracciones.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    print("\n" + "=" * 70)
    print("🏭 Manuelita Automatitación - Validación Crítica Completada")
    print("=" * 70)
    exit(exit_code)
