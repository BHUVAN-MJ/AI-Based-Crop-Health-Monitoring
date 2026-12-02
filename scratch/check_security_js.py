import os
import re

js_dir = 'static/js'
for f in os.listdir(js_dir):
    if f.endswith('.js'):
        with open(os.path.join(js_dir, f), 'r', encoding='utf-8') as fh:
            content = fh.read()
        matches = re.findall(r'(?i)(api[_-]?key|secret|client[_-]?secret)\s*[:=]\s*["\']([^"\']+)["\']', content)
        print(f"{f}: {len(matches)} matches")
        for m in matches:
            print(f"  Warning in {f}: {m[0]}")

