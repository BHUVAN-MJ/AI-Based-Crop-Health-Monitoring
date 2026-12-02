import re

with open("templates/index.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Extract all id="..." from html
html_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html_content))
print(f"Total HTML IDs found in templates/index.html: {len(html_ids)}")

js_files = [
    "static/js/app.js",
    "static/js/camera.js",
    "static/js/satellite.js",
    "static/js/market.js"
]

missing_ids = {}
for js_path in js_files:
    with open(js_path, "r", encoding="utf-8") as f:
        js_code = f.read()
    
    # Matches document.getElementById("...") or $('#...')
    ids_in_js = re.findall(r'document\.getElementById\(["\']([^"\']+)["\']\)', js_code)
    for elem_id in ids_in_js:
        if elem_id not in html_ids:
            if js_path not in missing_ids:
                missing_ids[js_path] = set()
            missing_ids[js_path].add(elem_id)

if missing_ids:
    print("\n[WARNING] JavaScript references element IDs NOT found in templates/index.html:")
    for js_path, ids in missing_ids.items():
        print(f"  {js_path}:")
        for i in sorted(ids):
            print(f"    - {i}")
else:
    print("\nALL getElementById references in JS files exist in templates/index.html!")

