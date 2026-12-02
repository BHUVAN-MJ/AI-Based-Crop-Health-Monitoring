import sqlite3
import os

db_path = os.path.abspath('database/crop_health.db')
conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = [r[0] for r in c.fetchall()]
print(f"Current Post-Test Production Database Counts ({len(tables)} tables):")
for t in tables:
    cnt = c.execute(f"SELECT count(*) FROM '{t}'").fetchone()[0]
    print(f"  {t:<28}: {cnt}")
conn.close()

