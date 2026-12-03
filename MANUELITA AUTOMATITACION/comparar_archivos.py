import pandas as pd

# Leer ambos archivos
original = pd.read_excel('exel de prueba.xlsx')
resultado = pd.read_excel('resultado_deepseek_20261104_092829.xlsx')

print('=' * 80)
print('COMPARACIÓN: ARCHIVO ORIGINAL VS RESULTADO')
print('=' * 80)

print('\nARCHIVO ORIGINAL (exel de prueba.xlsx):')
print(f'  Procesos: {len(original)}')
print(f'  Códigos con datos: {original["codigo"].notna().sum()}')
print(f'  Cantidades con datos: {original["can"].notna().sum()}')
print(f'  Desc largas con datos: {original["desc larga"].notna().sum()}')
print(f'  Unidades con datos: {original["und"].notna().sum()}')

print('\nARCHIVO RESULTADO (resultado_deepseek_20261104_092829.xlsx):')
print(f'  Procesos: {len(resultado)}')
print(f'  Códigos con datos: {resultado["codigo"].notna().sum()}')
print(f'  Cantidades con datos: {resultado["can"].notna().sum()}')
print(f'  Desc largas con datos: {resultado["desc larga"].notna().sum()}')
print(f'  Unidades con datos: {resultado["und"].notna().sum()}')

print('\n' + '=' * 80)
print('MEJORA OBTENIDA')
print('=' * 80)
print(f'  Códigos extraídos: +{resultado["codigo"].notna().sum() - original["codigo"].notna().sum()}')
print(f'  Cantidades extraídas: +{resultado["can"].notna().sum() - original["can"].notna().sum()}')
print(f'  Desc largas extraídas: +{resultado["desc larga"].notna().sum() - original["desc larga"].notna().sum()}')
print(f'  Unidades extraídas: +{resultado["und"].notna().sum() - original["und"].notna().sum()}')

print('\n' + '=' * 80)
print('DETALLE DE DATOS EXTRAÍDOS')
print('=' * 80)

for i, row in resultado.iterrows():
    if pd.notna(row['codigo']) and pd.notna(row['can']):
        print(f'\nProceso {row["N° PROCESO"]}:')
        print(f'  ✅ Código: {int(row["codigo"])}')
        print(f'  ✅ Cantidad: {row["can"]} {row["und"]}')
        print(f'  ✅ Desc: {row["desc larga"][:60]}...')
    else:
        print(f'\nProceso {row["N° PROCESO"]}:')
        print(f'  ⚠️ Datos no extraídos del portal')

print('\n' + '=' * 80)
