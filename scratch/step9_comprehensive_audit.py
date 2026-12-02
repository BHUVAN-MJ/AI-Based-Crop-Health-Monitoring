import sqlite3
import os
import json
import re

DB_PATH = 'database/crop_health.db'

def run_db_audit():
    print("=== DATABASE INTEGRITY AUDIT ===")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # 1. Tables and structure
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    tables = [row['name'] for row in c.fetchall()]
    print(f"Total user-defined tables: {len(tables)}")
    
    table_details = {}
    for t in tables:
        c.execute(f"PRAGMA table_info('{t}')")
        cols = c.fetchall()
        c.execute(f"PRAGMA foreign_key_list('{t}')")
        fks = c.fetchall()
        c.execute(f"PRAGMA index_list('{t}')")
        indices = c.fetchall()
        c.execute(f"SELECT COUNT(*) as cnt FROM '{t}'")
        row_count = c.fetchone()['cnt']
        
        pks = [col['name'] for col in cols if col['pk'] > 0]
        col_names = [col['name'] for col in cols]
        
        table_details[t] = {
            'rows': row_count,
            'pks': pks,
            'fks': [dict(fk) for fk in fks],
            'indices': [dict(idx) for idx in indices],
            'cols': col_names
        }
        print(f"  [{t}] rows: {row_count}, PK: {pks}, FKs: {len(fks)}, Indices: {len(indices)}")
    
    # Check foreign key violations
    c.execute("PRAGMA foreign_key_check")
    fk_violations = c.fetchall()
    print(f"PRAGMA foreign_key_check violations: {len(fk_violations)}")
    if fk_violations:
        for v in fk_violations:
            print(f"  Violation: table={v[0]}, rowid={v[1]}, target={v[2]}, fkid={v[3]}")
            
    # Check duplicate users
    c.execute("SELECT username, COUNT(*) as cnt FROM users GROUP BY username HAVING cnt > 1")
    dup_users = c.fetchall()
    print(f"Duplicate usernames: {len(dup_users)}")
    
    # Check duplicate market prices
    c.execute("SELECT crop_name, state_name, district_name, market_name, price_date, COUNT(*) as cnt FROM market_prices GROUP BY crop_name, state_name, district_name, market_name, price_date HAVING cnt > 1")
    dup_prices = c.fetchall()
    print(f"Duplicate market prices (composite key): {len(dup_prices)}")
    
    # Check orphan scans
    c.execute("SELECT COUNT(*) as cnt FROM disease_scans WHERE user_id NOT IN (SELECT id FROM users)")
    orphan_scans = c.fetchone()['cnt']
    print(f"Orphan disease_scans (user_id not in users): {orphan_scans}")
    
    # Check expert requests & messages
    c.execute("SELECT COUNT(*) as cnt FROM expert_requests WHERE user_id NOT IN (SELECT id FROM users)")
    orphan_requests = c.fetchone()['cnt']
    print(f"Orphan expert_requests (user_id not in users): {orphan_requests}")
    if orphan_requests > 0:
        c.execute("SELECT id, user_id, crop_type, issue_description FROM expert_requests WHERE user_id NOT IN (SELECT id FROM users)")
        for orow in c.fetchall():
            print(f"  Known preserved historical orphan: request_id={orow['id']}, user_id={orow['user_id']}, crop={orow['crop_type']}")
            
    c.execute("SELECT COUNT(*) as cnt FROM consultation_messages WHERE request_id NOT IN (SELECT id FROM expert_requests)")
    orphan_msgs = c.fetchone()['cnt']
    print(f"Orphan consultation_messages (request_id not in expert_requests): {orphan_msgs}")
    
    # Multi-farmer accounts check
    c.execute("SELECT id, username, email, role, session_version FROM users ORDER BY id")
    users = c.fetchall()
    print(f"\nUser accounts in database ({len(users)}):")
    for u in users:
        print(f"  User ID {u['id']}: username='{u['username']}', email='{u['email']}', role='{u['role']}', session_version={u['session_version']}")
        # count their scans and requests
        c.execute("SELECT COUNT(*) as cnt FROM disease_scans WHERE user_id = ?", (u['id'],))
        scnt = c.fetchone()['cnt']
        c.execute("SELECT COUNT(*) as cnt FROM expert_requests WHERE user_id = ?", (u['id'],))
        rcnt = c.fetchone()['cnt']
        print(f"    -> Associated scans: {scnt}, Expert requests: {rcnt}")

    conn.close()
    return table_details

if __name__ == '__main__':
    run_db_audit()

