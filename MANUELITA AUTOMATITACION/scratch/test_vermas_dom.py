import sys, time
sys.path.insert(0, '..')
from selenium.webdriver.common.by import By
from extractor_multiitem import ExtractorMultiItem as E

e = E()
e.configurar_driver()
e.login()
print('NAV', e.navegar_a_detalle('25973'))
time.sleep(3)
d = e.driver
links = d.find_elements(By.XPATH, "//a[contains(translate(., 'VERMÁS', 'vermas'), 'ver mas')]")
links = [l for l in links if l.is_displayed()]
print('LINKS', len(links))
if links:
    d.execute_script("arguments[0].scrollIntoView({block:'center'});", links[0])
    time.sleep(1)
    d.execute_script("arguments[0].click();", links[0])
    time.sleep(3)
    iframes = d.find_elements(By.TAG_NAME, 'iframe')
    print('IFRAMES', len(iframes))
    for idx, fr in enumerate(iframes):
        print('IFRAME', idx, fr.get_attribute('id'), fr.get_attribute('src'), fr.is_displayed())
        try:
            d.switch_to.frame(fr)
            body_txt = d.execute_script("return document.body ? document.body.innerText : ''")
            print('IFRAME_TXT_LEN', len(body_txt), repr(body_txt[:400]))
            d.switch_to.default_content()
        except Exception as ex:
            print('IFRAME_ERR', ex)
            d.switch_to.default_content()
    # Also check main DOM for '6 ranura'
    found = d.execute_script("""
        const out = [];
        document.querySelectorAll('*').forEach(el => {
            const t = el.innerText || '';
            if (t.includes('6 ranura') && el.children.length <= 3) {
                out.push([el.tagName, el.id, el.className, el.offsetParent !== null, t.length, t]);
            }
        });
        return out;
    """)
    print('MAIN_DOM_FOUND', len(found))
    for item in found[:3]:
        print('ITEM', item[:5], repr(item[5][:500]))
d.quit()
