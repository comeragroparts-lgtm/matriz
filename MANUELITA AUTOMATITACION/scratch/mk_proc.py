import sys
import openpyxl
proc = sys.argv[1]
wb = openpyxl.load_workbook('../exel de prueba_backup_20261120.xlsx')
ws = wb.worksheets[0]
for r in range(ws.max_row, 1, -1):
    if str(ws.cell(r, 2).value).strip() != proc:
        ws.delete_rows(r)
wb.save(f'solo_{proc}.xlsx')
print(ws.max_row - 1, 'fila(s)')
