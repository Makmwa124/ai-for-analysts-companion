# Chapter 3 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")

def schema_card(table, con, max_values=4):
    df = pd.read_sql(f"SELECT * FROM {table}", con)
    types = pd.read_sql(f"PRAGMA table_info({table})", con)
    types = dict(zip(types["name"], types["type"]))
    lines = [f"{table}: {len(df):,} rows"]
    for col in df.columns:
        s = df[col]
        n_null = s.isna().sum()
        info = f"  {col} {types[col]}"
        if n_null:
            info += f", {n_null} null"
        if pd.api.types.is_numeric_dtype(s):
            info += f", {s.min():g} to {s.max():g}"
        elif s.nunique() <= max_values:
            vals = s.dropna().value_counts().index
            info += ", values: " + ", ".join(vals)
        elif col.endswith(("_ts", "_date")):
            info += f", {s.min()} to {s.max()}"
        else:
            ex = s.iloc[0]
            info += f", {s.nunique():,} distinct, e.g. {ex}"
        lines.append(info)
    return "\n".join(lines)


print(schema_card("orders", con))


print(schema_card("returns", con))
