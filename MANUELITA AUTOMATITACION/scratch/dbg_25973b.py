import sys, time
sys.path.insert(0, '..')
from selenium.webdriver.common.by import By
from extractor_multiitem import ExtractorMultiItem as E
e = E()
e.configurar_driver()
e.login()
print('NAV', e.navegar_a_detalle('25973'))
time.sleep(4)
d = e.driver
links = d.find_elements(By.XPATH, "//a[contains(translate(., 'VERMÁS', 'vermas'), 'ver mas') or contains(., 'Ver mas')]")
print('LINKS', len(links))
d.execute_script("arguments[0].scrollIntoView({block:'center'});", links[0])
time.sleep(1)
d.execute_script("arguments[0].click();", links[0])
time.sleep(3)
js = """
const res=[];
document.querySelectorAll('div,span,p,td,textarea').forEach(el=>{
  const t=(el.innerText||el.value||'');
  if(t.length>300 && /ranura/i.test(t) && el.children.length<6){
    res.push([el.tagName, el.id, el.className, t.length, t.slice(0,3000)]);
  }
});
const dlg=Array.from(document.querySelectorAll('.modal,[role=dialog],.gx-popup,.popup,[id*=popup],[id*=Popup]')).filter(x=>x.offsetParent!==null).map(x=>[x.tagName,x.id,x.className,(x.innerText||'').slice(0,200)]);
return {res:res.slice(0,6), dlg:dlg.slice(0,6)};
"""
r = d.execute_script(js)
print('DLG', r['dlg'])
for x in r['res']:
    print('RES', x[:4])
    print('TXT', x[4])
    print('----')
d.save_screenshot('v25973_click.png')
d.quit()
