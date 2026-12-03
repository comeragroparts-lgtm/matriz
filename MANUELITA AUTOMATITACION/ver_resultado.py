import pandas as pd

# Leer el archivo de resultado más reciente
df = pd.read_excel('resultado_deepseek_20261104_092829.xlsx')

print('=' * 80)
print('RESULTADOS DEL PROCESAMIENTO DEL ARCHIVO DE PRUEBA')
print('=' * 80)
print(f'\nTotal de registros procesados: {len(df)}')
print(f'\nColumnas: {list(df.columns)}')
print('\n')
print(df.to_string())
print('\n' + '=' * 80)
print('RESUMEN DE DATOS EXTRAÍDOS')
print('=' * 80)
print(f'Procesos exitosos: {len(df)}')
print(f'Códigos extraídos: {df["codigo"].notna().sum()} de {len(df)}')
print(f'Cantidades extraídas: {df["can"].notna().sum()} de {len(df)}')
print(f'Unidades de medida: {df["und"].notna().sum()} de {len(df)}')
print(f'Descripciones largas: {df["desc larga"].notna().sum()} de {len(df)}')
print(f'Fechas de entrega: {df["FECHA FIN"].notna().sum()} de {len(df)}')
print('\n' + '=' * 80)
print('VALIDACIÓN DE CALIDAD')
print('=' * 80)

# Validar cantidades (no deben ser '99' ni códigos)
cantidades_invalidas = 0
for i, row in df.iterrows():
    can = str(row['can']).strip()
    if can == '99' or (can.isdigit() and len(can) > 4):
        cantidades_invalidas += 1
        print(f'⚠️ Proceso {row["N° PROCESO"]}: Cantidad potencialmente incorrecta: {can}')

if cantidades_invalidas == 0:
    print('✅ Todas las cantidades son válidas (sin placeholders "99")')
else:
    print(f'⚠️ Se encontraron {cantidades_invalidas} cantidades potencialmente incorrectas')

print('\n' + '=' * 80)
