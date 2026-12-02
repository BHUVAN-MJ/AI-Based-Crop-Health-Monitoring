import sqlite3
import os
import json

db_path = 'database/crop_health.db'
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
c = conn.cursor()

# 1. Users table
print("=== ISSUE 1: USERS TABLE ===")
c.execute("SELECT id, name, email, phone, role, preferred_language, location_name, session_version FROM users")
users = [dict(r) for r in c.fetchall()]
for u in users:
    print(f"User ID {u['id']}: name='{u['name']}', email='{u['email']}', phone='{u['phone']}', role='{u['role']}', session_version={u['session_version']}")

# Check password hash algorithm prefix without revealing hash
c.execute("SELECT id, substr(password_hash, 1, 15) as hash_prefix, length(password_hash) as hash_len FROM users")
for p in c.fetchall():
    print(f"User ID {p[0]}: hash_prefix='{p[1]}...', length={p[2]}")

# 2. Foreign keys and manual orphan checks
print("\n=== ISSUE 3: FOREIGN KEYS & ORPHANS ===")
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = [r[0] for r in c.fetchall()]
for t in tables:
    c.execute(f"PRAGMA foreign_key_list('{t}')")
    fks = c.fetchall()
    if fks:
        print(f"Table '{t}' has declared FKs: {fks}")

c.execute("PRAGMA foreign_key_check")
fk_violations = c.fetchall()
print(f"PRAGMA foreign_key_check: {len(fk_violations)} violations")

# Manual orphan checks
c.execute("SELECT COUNT(*) FROM disease_scans WHERE user_id NOT IN (SELECT id FROM users)")
orphan_scans = c.fetchone()[0]
print(f"Manual orphan disease_scans -> users: {orphan_scans}")

c.execute("SELECT id, user_id, crop_name FROM expert_requests WHERE user_id NOT IN (SELECT id FROM users)")
orphan_requests = c.fetchall()
print(f"Manual orphan expert_requests -> users: {len(orphan_requests)}")
for r in orphan_requests:
    print(f"  Orphan request: id={r[0]}, user_id={r[1]}, crop={r[2]}")

c.execute("SELECT COUNT(*) FROM expert_messages WHERE request_id NOT IN (SELECT id FROM expert_requests)")
orphan_messages = c.fetchone()[0]
print(f"Manual orphan expert_messages -> expert_requests: {orphan_messages}")

c.execute("SELECT COUNT(*) FROM account_init_tokens WHERE user_id NOT IN (SELECT id FROM users)")
orphan_tokens = c.fetchone()[0]
print(f"Manual orphan account_init_tokens -> users: {orphan_tokens}")

c.execute("SELECT COUNT(*) FROM alerts WHERE user_id NOT IN (SELECT id FROM users)")
orphan_alerts = c.fetchone()[0]
print(f"Manual orphan alerts -> users: {orphan_alerts}")

c.execute("SELECT COUNT(*) FROM treatment_recommendations WHERE crop_name NOT IN (SELECT name FROM crops)")
orphan_treatments = c.fetchone()[0]
print(f"Manual orphan treatment_recommendations -> crops: {orphan_treatments}")

conn.close()

