import pandas as pd

df = pd.read_excel('apps/app_manuelita/exel de prueba.xlsx')

print('=== ANÁLISIS DEL EXCEL ===')
print(f'Total filas: {len(df)}')
print(f'\nFilas con codigo vacío: {df["codigo"].isna().sum()}')
print(f'Filas con can vacío: {df["can"].isna().sum()}')
print(f'Filas con desc larga vacío: {df["desc larga"].isna().sum()}')

# Ver cuáles tienen campos vacíos
vacios = df[(df['codigo'].isna()) | (df['can'].isna()) | (df['desc larga'].isna())]
print(f'\n=== PROCESOS CON CAMPOS VACÍOS: {len(vacios)} ===')
for idx, row in vacios.iterrows():
    proceso = row['N° PROCESO']
    codigo = 'VACÍO' if pd.isna(row['codigo']) else 'OK'
    can = 'VACÍO' if pd.isna(row['can']) else 'OK'
    desc = 'VACÍO' if pd.isna(row['desc larga']) else 'OK'
    print(f'Proceso {proceso}: codigo={codigo}, can={can}, desc={desc}')
