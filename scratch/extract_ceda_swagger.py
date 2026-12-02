import urllib.request
import ssl
import json
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request('https://api.ceda.ashoka.edu.in/documentation/swagger-ui-init.js', headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
    js = r.read().decode('utf-8', errors='ignore')

idx = js.find('"swaggerDoc":')
if idx != -1:
    end_idx = js.find(',\n  "customOptions"', idx)
    if end_idx == -1:
        end_idx = js.find(', "customOptions"', idx)
    if end_idx == -1:
        end_idx = js.find(',"customOptions"', idx)
    raw_json = js[idx + len('"swaggerDoc":'):end_idx].strip()
    doc = json.loads(raw_json)
    print('OpenAPI Version:', doc.get('openapi') or doc.get('swagger'))
    print('Paths:', list(doc.get('paths', {}).keys()))
    with open('scratch/ceda_openapi.json', 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2)
    print('Saved swagger doc to scratch/ceda_openapi.json')
else:
    print('swaggerDoc not found in js')
