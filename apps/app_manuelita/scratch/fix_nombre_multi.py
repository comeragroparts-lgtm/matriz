import sys, time
sys.path.insert(0, '..')
import openpyxl
from extractor_multiitem import ExtractorMultiItem as E

PROCS = ['30500', '30461']
e = E()
e.configurar_driver()
e.login()
nombres = {}
for p in PROCS:
    if not e.navegar_a_detalle(p):
        print('NAVFAIL', p); continue
    if e._hay_oatgrid():
        items = e._leer_todas_paginas()
        nombres[p] = items
        for it in items:
            print('ITEM', p, it['num'], it['codigo'], it['cantidad'], '|', it['nombre'])
e.driver.quit()

fname = '../exel de prueba.xlsx'
wb = openpyxl.load_workbook(fname)
ws = wb.worksheets[0]
h = {c.value: i + 1 for i, c in enumerate(ws[1])}
for p, items in nombres.items():
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(r, h['N° PROCESO']).value).strip() == p and not ws.cell(r, 1).fill.fill_type:
            ws.cell(r, h['NOMBRE'], items[0]['nombre'])
            print('FIXED', p, 'fila', r, '=>', items[0]['nombre'])
            break
wb.save(fname)
print('SAVED')
