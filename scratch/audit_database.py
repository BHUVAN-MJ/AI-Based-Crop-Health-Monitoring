import sqlite3
import json

db_path = "database/crop_health.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")
cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
tables = cursor.fetchall()

print("=" * 70)
print("DATABASE TABLES INVENTORY & ROW COUNTS")
print("=" * 70)

table_names = []
for t in tables:
    name = t["name"]
    table_names.append(name)
    cursor.execute(f"SELECT COUNT(*) as cnt FROM {name}")
    count = cursor.fetchone()["cnt"]
    cursor.execute(f"PRAGMA table_info({name})")
    cols = cursor.fetchall()
    col_summary = [f"{c['name']} ({c['type']}{' NOT NULL' if c['notnull'] else ''}{' PK' if c['pk'] else ''})" for c in cols]
    print(f"\nTABLE: {name} (Records: {count})")
    print(f"  Columns ({len(cols)}): {', '.join(col_summary)}")
    cursor.execute(f"PRAGMA index_list({name})")
    indexes = cursor.fetchall()
    if indexes:
        idx_names = [f"{idx['name']} ({'UNIQUE' if idx['unique'] else 'NON-UNIQUE'})" for idx in indexes]
        print(f"  Indexes: {', '.join(idx_names)}")

print("\n" + "=" * 70)
print("FOREIGN KEY CHECK")
print("=" * 70)
cursor.execute("PRAGMA foreign_key_check;")
fk_violations = cursor.fetchall()
if fk_violations:
    print(f"FOREIGN KEY VIOLATIONS DETECTED: {len(fk_violations)}")
    for fkv in fk_violations:
        print(f"  Table: {fkv[0]}, Rowid: {fkv[1]}, Target: {fkv[2]}, FK-ID: {fkv[3]}")
else:
    print("Zero foreign key violations detected across all tables.")

print("\n" + "=" * 70)
print("ORPHANED RECORDS CHECK")
print("=" * 70)

# Check orphaned disease_scans (user_id not in users)
cursor.execute("SELECT id, user_id FROM disease_scans WHERE user_id NOT IN (SELECT id FROM users);")
orphan_scans = cursor.fetchall()
print(f"Orphaned disease_scans (non-existent user_id): {len(orphan_scans)}")

# Check orphaned expert_requests (user_id not in users)
cursor.execute("SELECT id, user_id FROM expert_requests WHERE user_id NOT IN (SELECT id FROM users);")
orphan_reqs = cursor.fetchall()
print(f"Orphaned expert_requests (non-existent user_id): {len(orphan_reqs)}")
if orphan_reqs:
    for r in orphan_reqs:
        print(f"  - Request ID: {r['id']}, User ID: {r['user_id']} (Historical preserved)")

# Check orphaned expert_messages (request_id not in expert_requests)
cursor.execute("SELECT id, request_id FROM expert_messages WHERE request_id NOT IN (SELECT id FROM expert_requests);")
orphan_msgs = cursor.fetchall()
print(f"Orphaned expert_messages (non-existent request_id): {len(orphan_msgs)}")

# Check orphaned alerts (user_id not in users)
cursor.execute("SELECT id, user_id FROM alerts WHERE user_id NOT IN (SELECT id FROM users);")
orphan_alerts = cursor.fetchall()
print(f"Orphaned alerts (non-existent user_id): {len(orphan_alerts)}")

# Check duplicate users by phone
cursor.execute("SELECT phone, COUNT(*) as c FROM users GROUP BY phone HAVING c > 1;")
dup_users = cursor.fetchall()
print(f"Duplicate phone numbers in users table: {len(dup_users)}")

# Check duplicate market prices on unique key
cursor.execute("SELECT crop_name, state_name, market_name, variety, price_date, COUNT(*) as c FROM market_prices GROUP BY crop_name, state_name, market_name, variety, price_date HAVING c > 1;")
dup_prices = cursor.fetchall()
print(f"Duplicate market_prices records: {len(dup_prices)}")

conn.close()

