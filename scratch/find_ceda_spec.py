import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request('https://api.ceda.ashoka.edu.in/documentation/', headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
        html = r.read().decode('utf-8', errors='ignore')
    print('HTML length:', len(html))
    matches = re.findall(r'https?://[^\s"\'<>]+|\/[^\s"\'<>]+\.(?:json|yaml|js)', html)
    for m in matches:
        print('Found link:', m)
except Exception as e:
    print('Error:', e)

