"""
Genera Plantilla EXIROS.xlsx con los mismos estilos que el archivo original
pero sin datos privados
"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border
from pathlib import Path
import shutil

print("=" * 70)
print("GENERANDO PLANTILLA EXIROS CON ESTILOS ORIGINALES")
print("=" * 70)

# 1. Copiar archivo original
print("\n[1/4] Copiando archivo original...")
original_path = Path("Copia de EXIROS (005).xlsx")
plantilla_path = Path("templates/Plantilla EXIROS.xlsx")

if not original_path.exists():
    print(f"❌ ERROR: No se encuentra {original_path}")
    exit(1)

# Copiar archivo completo para mantener TODOS los estilos
shutil.copy(original_path, plantilla_path)
print(f"✓ Copiado: {original_path} → {plantilla_path}")

# 2. Abrir y limpiar datos
print("\n[2/4] Abriendo plantilla...")
wb = openpyxl.load_workbook(plantilla_path)
ws = wb['Control actual Exiros']
print(f"✓ Hoja: {ws.title}")
print(f"  - Filas: {ws.max_row}")
print(f"  - Columnas: {ws.max_column}")

# 3. Eliminar datos (mantener solo fila 1 con encabezados y fila 2 vacía)
print("\n[3/4] Eliminando datos privados...")
filas_eliminadas = 0

# Eliminar desde la última fila hacia arriba (evita problemas de índices)
for row_idx in range(ws.max_row, 2, -1):  # De última fila hasta fila 3
    ws.delete_rows(row_idx)
    filas_eliminadas += 1

# Agregar una fila vacía en fila 2 para que tenga estructura
ws.append([None] * ws.max_column)

print(f"✓ Eliminadas {filas_eliminadas} filas con datos")
print(f"  - Filas restantes: {ws.max_row} (encabezado + 1 fila vacía)")

# 4. Guardar
print("\n[4/4] Guardando plantilla...")
wb.save(plantilla_path)
print(f"✓ Guardada: {plantilla_path}")

# 5. Verificar
print("\n" + "=" * 70)
print("VERIFICACIÓN FINAL")
print("=" * 70)
wb_check = openpyxl.load_workbook(plantilla_path)
ws_check = wb_check['Control actual Exiros']

print(f"\n✅ Plantilla generada correctamente:")
print(f"   - Archivo: {plantilla_path}")
print(f"   - Filas: {ws_check.max_row}")
print(f"   - Columnas: {ws_check.max_column}")
print(f"   - Color fila 1: {ws_check['A1'].fill.start_color.rgb}")
print(f"   - Fuente: {ws_check['A1'].font.name}, {ws_check['A1'].font.size}pt")
print(f"   - Bold: {ws_check['A1'].font.bold}")
print(f"\n✅ ¡Listo! La plantilla tiene los mismos estilos que el original.")
print("=" * 70)
