"""
Script para actualizar el archivo 'exel de prueba.xlsx' con los datos extraídos
"""
import pandas as pd
import shutil
from datetime import datetime

# Hacer backup del archivo original
print("=" * 80)
print("📋 ACTUALIZANDO ARCHIVO DE PRUEBA CON DATOS EXTRAÍDOS")
print("=" * 80)

# Crear backup
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"exel de prueba_backup_{timestamp}.xlsx"

try:
    shutil.copy2("exel de prueba.xlsx", backup_name)
    print(f"\n✅ Backup creado: {backup_name}")
except Exception as e:
    print(f"\n⚠️ No se pudo crear backup: {e}")

# Leer el archivo de resultados (con los datos extraídos)
print("\n📥 Leyendo datos extraídos del portal...")
df_resultado = pd.read_excel("resultado_deepseek_20261104_092829.xlsx")
print(f"   Procesos encontrados: {len(df_resultado)}")

# Mostrar qué datos se van a copiar
print("\n📊 DATOS A COPIAR:")
print("-" * 80)
for i, row in df_resultado.iterrows():
    proceso = row['N° PROCESO']
    codigo = row['codigo']
    cantidad = row['can']
    und = row['und']
    
    if pd.notna(codigo) and pd.notna(cantidad):
        print(f"  Proceso {proceso}:")
        print(f"    Código: {int(codigo) if pd.notna(codigo) else 'N/A'}")
        print(f"    Cantidad: {cantidad} {und}")
        print(f"    Desc: {str(row['desc larga'])[:50]}...")
        print()

# Guardar el archivo actualizado
print("💾 Guardando archivo actualizado...")
df_resultado.to_excel("exel de prueba.xlsx", index=False)

print("\n✅ ACTUALIZACIÓN COMPLETADA")
print("=" * 80)
print(f"\n📄 Archivo actualizado: exel de prueba.xlsx")
print(f"📄 Backup guardado en: {backup_name}")

# Verificar el resultado
print("\n🔍 VERIFICANDO DATOS ACTUALIZADOS...")
df_verificacion = pd.read_excel("exel de prueba.xlsx")
print(f"   Total de procesos: {len(df_verificacion)}")
print(f"   Códigos con datos: {df_verificacion['codigo'].notna().sum()}")
print(f"   Cantidades con datos: {df_verificacion['can'].notna().sum()}")
print(f"   Descripciones largas: {df_verificacion['desc larga'].notna().sum()}")

print("\n" + "=" * 80)
print("✅ El archivo 'exel de prueba.xlsx' ahora contiene todos los datos extraídos")
print("=" * 80)
