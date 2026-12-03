import pandas as pd

# Leer el archivo actual
df = pd.read_excel('exel de prueba.xlsx')

print('=' * 80)
print('CONTENIDO ACTUAL DEL ARCHIVO "exel de prueba.xlsx"')
print('=' * 80)
print(f'\nTotal de procesos: {len(df)}')
print(f'Procesos únicos: {df["N° PROCESO"].nunique()}')

print('\nProcesos actuales (ordenados):')
procesos_actuales = sorted(df['N° PROCESO'].dropna().unique().astype(int).tolist())
for i, proceso in enumerate(procesos_actuales, 1):
    print(f'  {i:2d}. {proceso}')

print('\n' + '=' * 80)
print('DATOS POR PROCESO (resumen)')
print('=' * 80)

for i, row in df.iterrows():
    proceso = row['N° PROCESO']
    codigo = row['codigo']
    cantidad = row['can']
    und = row['und']
    
    print(f'\nProceso {proceso}:')
    if pd.notna(codigo) and pd.notna(cantidad):
        print(f'  ✅ Datos completos')
        print(f'  • Código: {int(codigo)}')
        print(f'  • Cantidad: {cantidad} {und}')
        print(f'  • Producto: {row["NOMBRE"][:30]}...')
    else:
        print(f'  ⚠️ Sin datos extraídos')

print('\n' + '=' * 80)