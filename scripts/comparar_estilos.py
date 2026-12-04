import openpyxl
from pathlib import Path

# Leer archivo original
original = openpyxl.load_workbook('Copia de EXIROS (005).xlsx')
ws_orig = original['Control actual Exiros']

# Leer plantilla
plantilla = openpyxl.load_workbook('templates/Plantilla EXIROS.xlsx')
ws_plant = plantilla['Control actual Exiros']

print('=== COMPARACIÓN DE ESTILOS ===')
print()
print('ARCHIVO ORIGINAL:')
print(f'  - Filas: {ws_orig.max_row}')
print(f'  - Columnas: {ws_orig.max_column}')
print(f'  - Color fila 1 (A1): {ws_orig["A1"].fill.start_color.rgb if ws_orig["A1"].fill else "Sin color"}')
print(f'  - Font fila 1 (A1): {ws_orig["A1"].font.name}, {ws_orig["A1"].font.size}pt, Bold={ws_orig["A1"].font.bold}')
print(f'  - Alineación (A1): {ws_orig["A1"].alignment.horizontal}')
print()
print('PLANTILLA:')
print(f'  - Filas: {ws_plant.max_row}')
print(f'  - Columnas: {ws_plant.max_column}')
print(f'  - Color fila 1 (A1): {ws_plant["A1"].fill.start_color.rgb if ws_plant["A1"].fill else "Sin color"}')
print(f'  - Font fila 1 (A1): {ws_plant["A1"].font.name}, {ws_plant["A1"].font.size}pt, Bold={ws_plant["A1"].font.bold}')
print(f'  - Alineación (A1): {ws_plant["A1"].alignment.horizontal}')
print()
print('=== ENCABEZADOS (Fila 1) ===')
for col in range(1, min(ws_orig.max_column, 15) + 1):
    orig_cell = ws_orig.cell(1, col)
    plant_cell = ws_plant.cell(1, col)
    mismo = "✓" if orig_cell.value == plant_cell.value else "✗"
    print(f'{mismo} Col {col}: "{orig_cell.value}" vs "{plant_cell.value}"')

print()
print('=== ANCHOS DE COLUMNA ===')
for col_letter in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']:
    orig_width = ws_orig.column_dimensions[col_letter].width
    plant_width = ws_plant.column_dimensions[col_letter].width
    mismo = "✓" if abs(orig_width - plant_width) < 0.1 else "✗"
    print(f'{mismo} Col {col_letter}: Orig={orig_width:.1f}, Plant={plant_width:.1f}')
