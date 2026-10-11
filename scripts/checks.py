"""Quick checks for model-written (or any) analysis code.

From AI for Analysts by Mathew Kariuki (Chapter 12).

    import sys; sys.path.insert(0, "scripts")
    from checks import reconcile, count_rows, checked_merge, missing_profile
"""
import pandas as pd


def reconcile(label, a, b, tol=0.01):
    """Compare two totals that should agree. Returns True if within tol."""
    diff = a - b
    status = "OK" if abs(diff) <= tol else "MISMATCH"
    print(f"{status}: {label}")
    print(f"  {a:,.2f} vs {b:,.2f} (diff {diff:,.2f})")
    return status == "OK"


def count_rows(sql, con):
    """Row count of any SQL query, without fetching the rows."""
    q = f"SELECT COUNT(*) AS n FROM ({sql})"
    return int(pd.read_sql(q, con)["n"].iloc[0])


def checked_merge(left, right, on, how="left", validate="many_to_one"):
    """merge() that validates key uniqueness and reports row counts.

    Raises pandas.errors.MergeError if the keys are not as unique as
    `validate` says. Prints the row counts before and after.
    """
    out = left.merge(right, on=on, how=how, validate=validate)
    print(f"merge on {on}: {len(left):,} rows in, {len(out):,} rows out")
    return out


def missing_profile(before, after):
    """Missing values per column before and after a cleaning step."""
    prof = pd.DataFrame({"missing_before": before.isna().sum(),
                         "missing_after": after.isna().sum()})
    prof["new_missing"] = prof["missing_after"] - prof["missing_before"]
    return prof


def known_answer(func, cases):
    """Run func on {input: expected} cases and print ok/FAIL for each."""
    passed = True
    for arg, expected in cases.items():
        got = func(arg)
        ok = got == expected
        passed &= ok
        print(f"{'ok  ' if ok else 'FAIL'} {arg!r}: expected {expected!r}, got {got!r}")
    return passed
