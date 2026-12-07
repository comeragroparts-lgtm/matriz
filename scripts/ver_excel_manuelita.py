import pandas as pd
import openpyxl

# Leer Excel
df = pd.read_excel('apps/app_manuelita/exel de prueba.xlsx')

print('=== ESTRUCTURA DEL EXCEL DE PRUEBA ===')
print(f'Filas: {len(df)}')
print(f'Columnas: {len(df.columns)}')
print(f'\nColumnas:')
for i, col in enumerate(df.columns, 1):
    print(f'  {i}. {col}')

print(f'\n=== MUESTRA DE DATOS (primeras 3 filas) ===')
print(df.head(3).to_string())

# Ver estilos
wb = openpyxl.load_workbook('apps/app_manuelita/exel de prueba.xlsx')
ws = wb.active
print(f'\n=== ESTILOS ===')
print(f'Color fila 1 (A1): {ws["A1"].fill.start_color.rgb if ws["A1"].fill else "Sin color"}')
print(f'Fuente (A1): {ws["A1"].font.name}, {ws["A1"].font.size}pt, Bold={ws["A1"].font.bold}')

print(f'\n=== PROCESO DE EXTRACCIÓN ===')
print('1. Usuario carga "exel de prueba.xlsx" con columnas: N° PROCESO, codigo, can, und, desc larga')
print('2. ExtractorDeepSeekAPI/ExtractorMultiItem procesa cada proceso')
print('3. Para cada N° PROCESO:')
print('   - Busca en portal SECOP II')
print('   - Extrae datos de tabla oatgrid (multi-item) o Gridauxarticulos (single-item)')
print('   - Llena codigo, cantidad, und, descripción')
print('4. Genera resultado_deepseek_YYYYMMDD_HHMMSS.xlsx')
print('5. Script actualizar_excel_prueba.py copia datos a "exel de prueba.xlsx"')
