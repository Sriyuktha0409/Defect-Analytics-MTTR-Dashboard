"""Load data/bugs_clean.csv into a database, run sql/queries.sql, and export each result to reports/kpis/.

Default engine is SQLite (no install needed) so the project runs anywhere.
The SQL is standard and also runs on PostgreSQL (see README).
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

DB = "data/bugs.db"
Path(DB).unlink(missing_ok=True)
df = pd.read_csv("data/bugs_clean.csv")
con = sqlite3.connect(DB)
con.executescript(Path("sql/schema.sql").read_text())
cols = [r[1] for r in con.execute("PRAGMA table_info(bugs)")]
df = df[cols].astype(object).where(df[cols].notna(), None)
con.executemany(f"INSERT INTO bugs VALUES ({','.join('?' * len(cols))})", df.values.tolist())
con.commit()

blocks = re.split(r"^-- name:\s*(\w+)\s*$", Path("sql/queries.sql").read_text(), flags=re.M)[1:]
Path("reports/kpis").mkdir(parents=True, exist_ok=True)
for name, sql in zip(blocks[::2], blocks[1::2]):
    out = pd.read_sql_query(sql, con)
    out.to_csv(f"reports/kpis/{name}.csv", index=False)
    print(f"\n== {name} ({len(out)} rows) ==")
    print(out.head(8).to_string(index=False))
con.close()
