import pandas as pd

# Leer el archivo actualizado
df = pd.read_excel('exel de prueba.xlsx')

print('=' * 80)
print('CONTENIDO ACTUALIZADO DEL ARCHIVO: exel de prueba.xlsx')
print('=' * 80)
print(f'\nTotal de procesos: {len(df)}')
print('\n')

# Mostrar las columnas principales
columnas = ['N° PROCESO', 'codigo', 'can', 'und', 'NOMBRE', 'desc larga']
print(df[columnas].to_string())

print('\n' + '=' * 80)
print('RESUMEN DE DATOS')
print('=' * 80)
print(f'✅ Códigos llenos: {df["codigo"].notna().sum()}/7')
print(f'✅ Cantidades llenas: {df["can"].notna().sum()}/7')
print(f'✅ Unidades llenas: {df["und"].notna().sum()}/7')
print(f'✅ Descripciones largas llenas: {df["desc larga"].notna().sum()}/7')

print('\n' + '=' * 80)
print('DETALLE POR PROCESO')
print('=' * 80)

for i, row in df.iterrows():
    proceso = row['N° PROCESO']
    codigo = row['codigo']
    cantidad = row['can']
    und = row['und']
    
    print(f'\nProceso {proceso}:')
    if pd.notna(codigo) and pd.notna(cantidad):
        print(f'  ✅ Código: {int(codigo)}')
        print(f'  ✅ Cantidad: {cantidad} {und}')
        print(f'  ✅ Producto: {row["NOMBRE"]}')
        desc_corta = str(row['desc larga'])[:60] if pd.notna(row['desc larga']) else 'N/A'
        print(f'  ✅ Descripción: {desc_corta}...')
    else:
        print(f'  ⚠️ Sin datos extraídos del portal')

print('\n' + '=' * 80)
print('✅ ARCHIVO ACTUALIZADO EXITOSAMENTE')
print('=' * 80)
