import pandas as pd

df = pd.read_excel('resultado_deepseek_20260506_152241.xlsx')

print('=== EXCEL MÁS RECIENTE CON FECHAS ===')
print(f'Registros: {len(df)}')

# Verificar columnas disponibles
print(f'\nColumnas disponibles:')
for i, col in enumerate(df.columns):
    print(f'{i+1:2d}. {col}')

# Estadísticas clave
print(f'\n=== ESTADÍSTICAS ===')
if 'CODIGO_PRODUCTO' in df.columns:
    print(f'Códigos extraídos: {df["CODIGO_PRODUCTO"].notna().sum()}')
if 'FECHA_ENTREGA' in df.columns:
    print(f'Fechas no vacías: {df["FECHA_ENTREGA"].notna().sum()}')
if 'LUGAR_ENTREGA' in df.columns:
    print(f'Lugares no vacíos: {df["LUGAR_ENTREGA"].notna().sum()}')

# Distribución de cantidades
if 'CANTIDAD' in df.columns:
    print(f'\n=== DISTRIBUCIÓN DE CANTIDADES ===')
    print(df['CANTIDAD'].value_counts())

# Muestra de datos con todas las columnas clave
columnas_clave = []
for col in ['N° PROCESO', 'CANTIDAD', 'UND. MEDIDA', 'CODIGO_PRODUCTO', 'FECHA_ENTREGA', 'LUGAR_ENTREGA']:
    if col in df.columns:
        columnas_clave.append(col)

if columnas_clave:
    print(f'\n=== MUESTRA DE DATOS ===')
    muestra = df[columnas_clave].head(10)
    print(muestra.to_string())

# Análisis de fechas
if 'FECHA_ENTREGA' in df.columns:
    print(f'\n=== ANÁLISIS DE FECHAS ===')
    fechas_no_vacias = df[df['FECHA_ENTREGA'].notna()]
    if len(fechas_no_vacias) > 0:
        print(f'Procesos con fecha: {len(fechas_no_vacias)}/{len(df)} ({len(fechas_no_vacias)/len(df)*100:.1f}%)')
        fechas_unicas = fechas_no_vacias['FECHA_ENTREGA'].unique()
        print(f'Fechas únicas: {len(fechas_unicas)}')
        print(f'Fechas encontradas: {list(fechas_unicas[:10])}')
    else:
        print("No se encontraron fechas de entrega")

# Análisis de lugares
if 'LUGAR_ENTREGA' in df.columns:
    print(f'\n=== ANÁLISIS DE LUGARES ===')
    lugares_no_vacios = df[df['LUGAR_ENTREGA'].notna()]
    if len(lugares_no_vacios) > 0:
        print(f'Procesos con lugar: {len(lugares_no_vacios)}/{len(df)} ({len(lugares_no_vacios)/len(df)*100:.1f}%)')
        lugares_unicos = lugares_no_vacios['LUGAR_ENTREGA'].unique()
        print(f'Lugares únicos: {len(lugares_unicos)}')
        for i, lugar in enumerate(lugares_unicos[:5]):
            print(f'  {i+1}. {lugar}')
    else:
        print("No se encontraron lugares de entrega")

print(f'\n=== RESUMEN FINAL ===')
print(f'Archivo: resultado_deepseek_20260506_152241.xlsx')
print(f'Total registros: {len(df)}')
print(f'Procesamiento completado con mejoras de códigos y fechas')
