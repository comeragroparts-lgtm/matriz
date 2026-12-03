import sys, shutil
sys.path.insert(0, '..')
import openpyxl
from extractor_multiitem import ExtractorMultiItem as E

PROCS = ['30453', '30452', '25973']
e = E()
e.configurar_driver()
e.login()
nuevos = {}
for p in PROCS:
    res = e.extraer_cantidad_correcta(p)
    if res and res.get('descripcion_larga'):
        nuevos[p] = res['descripcion_larga']
        print(f"PROC {p} LEN={len(nuevos[p])} => {nuevos[p]}")
    else:
        print(f"PROC {p} FAILED")
e.driver.quit()

for fname in ['../exel de prueba.xlsx', '../exel de prueba_LLENO_20261120_083514.xlsx']:
    wb = openpyxl.load_workbook(fname)
    ws = wb.worksheets[0]
    h = {c.value: i + 1 for i, c in enumerate(ws[1])}
    updated = 0
    for r in range(2, ws.max_row + 1):
        p = str(ws.cell(r, h['N° PROCESO']).value or '').strip()
        if p in nuevos:
            ws.cell(r, h['desc larga'], nuevos[p])
            updated += 1
    wb.save(fname)
    print(f"SAVED {fname}: {updated} rows updated")
