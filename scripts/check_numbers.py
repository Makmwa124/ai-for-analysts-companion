"""Check the numbers in a drafted report against a summary table.

From AI for Analysts by Mathew Kariuki (Chapter 11).

Every number in the text should either appear in the table or be a
simple calculation from it (a percentage change or a difference
between two rows of the same column). Anything else is flagged for a
person to check. Four-digit years (1900-2099) are ignored.

Usage:
    from check_numbers import check_numbers, explain_numbers
    flags = check_numbers(text, summary_df)
    explain_numbers(text, summary_df)   # shows what each number matched
"""
import re

import pandas as pd

NUMBER = re.compile(r"\d[\d,]*\.?\d*")
TOL = 0.051


def allowed_numbers(df):
    """Return {value: description} for every value and simple change in df."""
    vals = {}
    for col in df.columns:
        s = pd.to_numeric(df[col], errors="raise")
        for idx, v in s.items():
            vals.setdefault(round(float(v), 2), f"{col} for {idx}")
        for a in s.index:
            for b in s.index:
                if a == b or s[b] == 0:
                    continue
                pct = round(100 * (s[a] / s[b] - 1), 1)
                vals.setdefault(pct, f"{col}: % change {b} to {a}")
                vals.setdefault(round(float(s[a] - s[b]), 1),
                                f"{col}: difference {b} to {a}")
    return vals


def _numbers(text):
    for raw in NUMBER.findall(text):
        raw = raw.rstrip(".,")
        x = float(raw.replace(",", ""))
        if raw.isdigit() and len(raw) == 4 and 1900 <= x <= 2099:
            continue  # a year, not a figure
        yield raw, x


def check_numbers(text, df):
    """List the numbers in text that can't be traced to df."""
    ok = allowed_numbers(df)
    return [raw for raw, x in _numbers(text)
            if not any(abs(x - v) < TOL for v in ok)]


def explain_numbers(text, df):
    """Print each number in text and what it matched in df, if anything."""
    ok = allowed_numbers(df)
    for raw, x in _numbers(text):
        match = next((d for v, d in ok.items() if abs(x - v) < TOL), None)
        print(f"{raw:>12}  {match or '** NOT FOUND - check by hand **'}")
