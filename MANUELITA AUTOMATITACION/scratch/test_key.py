import sys
sys.path.insert(0, '..')
from extractor_multiitem import ExtractorMultiItem as E
e = E()
print('KEY', e.api_key[:12])
print('RESP', e.consultar_deepseek('Responde SOLO JSON: {"ok": true}'))
