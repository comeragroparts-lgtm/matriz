"""
Script para crear un NUEVO archivo "exel de prueba.xlsx" con los procesos específicos
que el usuario ha proporcionado.
"""
import pandas as pd
import shutil
from datetime import datetime
import numpy as np

print("=" * 80)
print("📋 CREANDO NUEVO ARCHIVO DE PRUEBA CON LOS PROCESOS ESPECÍFICOS")
print("=" * 80)

# Hacer backup del archivo actual
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"exel de prueba_backup_viejo_{timestamp}.xlsx"

try:
    shutil.copy2("exel de prueba.xlsx", backup_name)
    print(f"\n✅ Backup del archivo actual creado: {backup_name}")
except Exception as e:
    print(f"\n⚠️ No se pudo crear backup: {e}")

# Los datos proporcionados por el usuario
datos_nuevos = [
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29129,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "TORNILLO P/CAJA TROZADOR CE-35101",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:30",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:30",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29110,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "LAURA AGUIRRE",
        "NOMBRE": "TALADRO PERCUTOR MAKITA HP332DSAE",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:30",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:30",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29014,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "CHAPA PUERTA LADO IZQUIERDO RE-255854",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29013,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "CHAPA P/CAPOT 231499",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29012,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "CRISTAL DE VENTANA TRASERA R-127903",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29011,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "VIDRIO VENTANA FRONTAL INF. LH. L-213349",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29008,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "SOPORTE PARA MOTOR 0290041739",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 29007,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "Nhora Yency Diaz",
        "NOMBRE": "SHIM PARA SOPORTE DE PALA 6G-1914",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "04/11/26",
        "HORA INICIO": "11:00",
        "FECHA FIN": "10/11/26",
        "HORA FIN": "11:00",
        "venta": np.nan
    },
    {
        "EMPRESA COMPRADORA": "MANUELITA S.A.",
        "N° PROCESO": 28932,
        "codigo": np.nan,
        "ESTADO PROCESO": "Abierto a proveedores",
        "ESTADO PARTICIPACIÓN": "Nuevo",
        "COMPRADOR": "LAURA AGUIRRE",
        "NOMBRE": "KIT EMPAQUE HIDR. GRUNDFOS P/N-96416240",
        "desc larga": np.nan,
        "und": np.nan,
        "can": np.nan,
        "FECHA INICIO": "03/11/26",
        "HORA INICIO": "13:20",
        "FECHA FIN": "06/11/26",
        "HORA FIN": "13:30",
        "venta": np.nan
    }
]

# Crear DataFrame
df_nuevo = pd.DataFrame(datos_nuevos)

print("\n📊 PROCESOS A INCLUIR EN EL NUEVO ARCHIVO:")
print("-" * 80)

for i, proceso in enumerate(datos_nuevos, 1):
    print(f"{i:2d}. Proceso {proceso['N° PROCESO']:5d} - {proceso['NOMBRE'][:40]}...")

print(f"\n📥 Total de procesos en el nuevo archivo: {len(df_nuevo)}")

# Guardar el nuevo archivo
print("\n💾 Guardando nuevo archivo 'exel de prueba.xlsx'...")
df_nuevo.to_excel("exel de prueba.xlsx", index=False)

print(f"\n✅ NUEVO ARCHIVO CREADO EXITOSAMENTE")
print("=" * 80)
print(f"\n📄 Archivo: exel de prueba.xlsx")
print(f"📊 Procesos incluidos: {len(df_nuevo)}")

# Verificar el archivo guardado
print("\n🔍 VERIFICANDO EL NUEVO ARCHIVO...")
df_verificacion = pd.read_excel("exel de prueba.xlsx")
print(f"   Total de registros: {len(df_verificacion)}")
print(f"   Columnas: {list(df_verificacion.columns)}")
print(f"   Datos faltantes (esperados):")
print(f"     • Códigos: {df_verificacion['codigo'].isna().sum()}/{len(df_verificacion)}")
print(f"     • Cantidades: {df_verificacion['can'].isna().sum()}/{len(df_verificacion)}")
print(f"     • Descripciones: {df_verificacion['desc larga'].isna().sum()}/{len(df_verificacion)}")
print(f"     • Unidades: {df_verificacion['und'].isna().sum()}/{len(df_verificacion)}")

print("\n" + "=" * 80)
print("🎯 LISTO PARA PROCESAR")
print("=" * 80)
print("\nEl archivo ahora contiene los 9 procesos específicos que me diste.")
print("Puedes ejecutar el extractor para llenar estos procesos con datos del portal.")
print("\nPara procesar: python procesar_prueba.py")
print("=" * 80)