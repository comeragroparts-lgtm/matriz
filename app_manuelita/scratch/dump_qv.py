import sys, time
sys.path.insert(0, '..')
from selenium.webdriver.common.by import By
from extractor_deepseek_api import ExtractorDeepSeekAPI as E

e = E()
e.configurar_driver()
e.login()
print('NAV', e.navegar_a_detalle('30461'))
for _ in range(25):
    if e.driver.find_elements(By.CSS_SELECTOR, 'table.oatgrid'):
        break
    time.sleep(1)
time.sleep(2)
c = e.driver.find_element(By.CSS_SELECTOR, "[id$='QUERYVIEWER1Container']")
html = c.get_attribute('outerHTML')
open('qv_30461.html', 'w', encoding='utf-8').write(html)
print('DUMPED', len(html))
e.driver.quit()
