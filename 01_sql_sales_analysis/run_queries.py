"""Runs every query in queries.sql and saves the output to results.md."""
import sqlite3
import pandas as pd

con = sqlite3.connect("data/shop.db")
out = ["# Query results\n"]
for block in open("queries.sql").read().split("-- name: ")[1:]:
    title, sql = block.split("\n", 1)
    df = pd.read_sql(sql, con)
    out.append(f"## {title}\n\n```\n{df.to_string(index=False)}\n```\n")
con.close()
open("results.md", "w").write("\n".join(out))
print("\n".join(out))
