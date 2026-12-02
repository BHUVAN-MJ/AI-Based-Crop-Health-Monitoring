import json

with open('scratch/ceda_openapi.json', 'r', encoding='utf-8') as f:
    spec = json.load(f)

for path, methods in spec.get('paths', {}).items():
    print('='*60)
    print(path)
    for method, details in methods.items():
        print(f"  Method: {method.upper()}")
        print(f"  Summary: {details.get('summary')}")
        print(f"  Description: {details.get('description')}")
        if 'parameters' in details:
            print(f"  Parameters: {details['parameters']}")
        if 'requestBody' in details:
            schema = details['requestBody'].get('content', {}).get('application/json', {}).get('schema', {})
            print(f"  RequestBody properties: {list(schema.get('properties', {}).keys())}")
            print(f"  Required: {schema.get('required', [])}")
            for p, p_info in schema.get('properties', {}).items():
                print(f"    - {p}: type={p_info.get('type')}, desc={p_info.get('description')}")

