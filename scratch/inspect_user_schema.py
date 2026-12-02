import sqlite3

conn = sqlite3.connect('database/crop_health.db')
c = conn.cursor()
for t in ['users', 'disease_scans', 'expert_requests', 'expert_messages', 'account_init_tokens']:
    print(f"--- Table: {t} ---")
    for col in c.execute(f"PRAGMA table_info('{t}')").fetchall():
        print(f"  cid={col[0]}, name={col[1]}, type={col[2]}, notnull={col[3]}, dflt_value={col[4]}, pk={col[5]}")
    for idx in c.execute(f"PRAGMA index_list('{t}')").fetchall():
        print(f"  Index: {idx}")
        for icol in c.execute(f"PRAGMA index_info('{idx[1]}')").fetchall():
            print(f"    col: {icol}")
    rows = c.execute(f"SELECT * FROM '{t}' LIMIT 3").fetchall()
    print(f"  Sample rows ({len(rows)}):")
    for r in rows:
        print(f"    {r}")
conn.close()

