import re

# 1. Extract all Flask routes in app.py
with open("app.py", "r", encoding="utf-8") as f:
    app_code = f.read()

route_matches = re.findall(r'@app\.route\(["\']([^"\']+)["\'](?:,\s*methods=\[([^\]]+)\])?\)', app_code)
backend_routes = {}
for r, methods in route_matches:
    cleaned_methods = [m.strip().strip("'\"") for m in methods.split(",")] if methods else ["GET"]
    backend_routes[r] = cleaned_methods

print(f"Total Backend Routes ({len(backend_routes)}):")
for r, m in sorted(backend_routes.items()):
    print(f"  {r} -> {m}")

# 2. Extract all fetch('/api/...') or url('/api/...') in frontend js and html
frontend_files = [
    "templates/index.html",
    "static/js/app.js",
    "static/js/camera.js",
    "static/js/satellite.js",
    "static/js/market.js",
    "static/js/translations.js"
]

frontend_api_calls = set()
for fp in frontend_files:
    with open(fp, "r", encoding="utf-8") as f:
        content = f.read()
    # match /api/[a-zA-Z0-9_\-/]+
    matches = re.findall(r'[\'"`](/api/[a-zA-Z0-9_\-/${}]+)[\'"`\?]', content)
    for m in matches:
        # normalize template string params
        norm = re.sub(r'\$\{[^}]+\}', '<int>', m)
        norm = re.sub(r'/[0-9]+$', '/<int>', norm)
        frontend_api_calls.add((fp, m, norm))

print(f"\nTotal Frontend API calls found: {len(frontend_api_calls)}")
mismatches = []
for fp, orig, norm in sorted(frontend_api_calls):
    # Check if norm or matching route exists in backend_routes
    found = False
    for br in backend_routes:
        br_norm = re.sub(r'<[^>]+>', '<int>', br)
        if norm == br_norm or orig == br or orig.startswith(br):
            found = True
            break
    if not found:
        mismatches.append((fp, orig, norm))
    else:
        # print(f"  OK: {orig} (in {fp})")
        pass

if mismatches:
    print("\n[WARNING] Mismatched Frontend API calls:")
    for fp, orig, norm in mismatches:
        print(f"  File: {fp} -> {orig} (normalized: {norm})")
else:
    print("\nALL Frontend API calls match registered backend routes!")

