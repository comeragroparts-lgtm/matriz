import sys, time
sys.path.insert(0, '..')
from extractor_multiitem import ExtractorMultiItem as E
e = E()
e.configurar_driver()
e.login()
print('NAV', e.navegar_a_detalle('30500'))
print('OAT', e._hay_oatgrid())
time.sleep(2)
print('TOTALPAG', e._total_paginas())
for it in e._leer_pagina():
    print('ROW', it['num'], it['codigo'], it['cantidad'], it['und_medida'], it['descripcion_larga'][:50])
txt = e.driver.execute_script("var t=document.querySelector('table.oatgrid'); return t? t.querySelectorAll('tbody tr').length : -1")
print('TR_COUNT', txt)
for x in e.driver.find_elements('xpath', "//*[contains(text(),'artículos añadidos') or contains(text(),'artículo añadido')]"):
    print('ARTS', x.text)
e.driver.save_screenshot('qv_30500.png')
e.driver.quit()
