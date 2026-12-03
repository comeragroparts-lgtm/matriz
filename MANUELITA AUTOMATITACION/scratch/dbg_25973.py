import sys, time
sys.path.insert(0, '..')
from extractor_multiitem import ExtractorMultiItem as E
e = E()
e.configurar_driver()
e.login()
print('NAV', e.navegar_a_detalle('25973'))
time.sleep(4)
d = e.driver
js = """
const out=[];
document.querySelectorAll('*').forEach(el=>{
  if(el.children.length===0){
    const t=(el.textContent||'').trim().toUpperCase();
    if(t==='VER MAS'||t==='VER MÁS'||t==='VER MAS...'||t.endsWith('VER MAS')||t.endsWith('VER MÁS')){
      out.push(el.parentElement.parentElement.outerHTML.slice(0,2500));
    }
  }
});
return out;
"""
r = d.execute_script(js)
print('N_VERMAS', len(r))
for x in r[:2]:
    print('HTML', x)
    print('-----')
d.save_screenshot('v25973.png')
d.quit()
