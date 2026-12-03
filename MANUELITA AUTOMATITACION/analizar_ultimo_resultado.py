import pandas as pd

df = pd.read_excel('resultado_deepseek_20260507_150431.xlsx')

print('=== ANÁLISIS DEL ÚLTIMO ARCHIVO ===')
print(f'Registros: {len(df)}')
print(f'Códigos no vacíos: {df["CODIGO_PRODUCTO"].notna().sum()}')
print(f'Descripciones no vacías: {df["DESC. CORTA"].notna().sum()}')
print(f'Cantidades: {df["CANTIDAD"].value_counts().to_dict()}')

print(f'\n=== MUESTRA DE DATOS ===')
for i, (idx, row) in enumerate(df[['N° PROCESO', 'CANTIDAD', 'CODIGO_PRODUCTO', 'DESC. CORTA']].head(10).iterrows()):
    codigo = str(int(row["CODIGO_PRODUCTO"])) if pd.notna(row["CODIGO_PRODUCTO"]) else "VACÍO"
    desc = row["DESC. CORTA"][:60] + "..." if len(str(row["DESC. CORTA"])) > 60 else str(row["DESC. CORTA"])
    print(f'{i+1:2d}. Proceso {int(row["N° PROCESO"]):5d}: {str(row["CANTIDAD"]):3s} UN | Código: {codigo:12s} | {desc}')

print(f'\n=== PROBLEMAS IDENTIFICADOS ===')
print('1. Códigos volvieron a estar vacíos')
print('2. Descripciones siguen siendo genéricas')
print('3. Cantidades volvieron a ser 99')

print(f'\n=== COMPARACIÓN CON ARCHIVO ANTERIOR ===')
print('Archivo anterior (20260506_152241.xlsx):')
print('- 40/41 códigos extraídos')
print('- 40/41 fechas extraídas')
print('- 40/41 lugares extraídos')
print('- Cantidades variables (1 y 99)')

print(f'\nArchivo actual (20260507_150431.xlsx):')
print(f'- {df["CODIGO_PRODUCTO"].notna().sum()}/{len(df)} códigos extraídos')
print(f'- {df["DESC. CORTA"].notna().sum()}/{len(df)} descripciones')
print(f'- Todas las cantidades son 99')

print(f'\n=== CAUSA POSIBLE ===')
print('La mejora en descripciones puede haber afectado la extracción de códigos y cantidades')
print('Necesito ajustar la lógica para no interferir con las extracciones existentes')
