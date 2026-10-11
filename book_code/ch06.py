# Chapter 6 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

raw = pd.read_csv("data/crm_export_messy.csv", dtype=str)

def shapes(s):
    return (s.str.replace(r"\d", "9", regex=True)
             .str.replace(r"[A-Za-z]", "A", regex=True)
             .value_counts())

print(shapes(raw["signup_date"]))
print(shapes(raw["lifetime_value"]).head(6))


import textwrap

counts = raw["state"].value_counts()
text = ", ".join(f"{k!r} {v}" for k, v in counts.items())
print(textwrap.fill(text, 60))


crm = pd.read_csv("data/crm_export_messy.csv")
crm["email"] = crm["email"].str.strip()
crm["state"] = crm["state"].str.upper().str.strip()
crm["signup_date"] = pd.to_datetime(crm["signup_date"],
                                    errors="coerce")
crm["lifetime_value"] = pd.to_numeric(
    crm["lifetime_value"].str.replace("$", ""), errors="coerce")
crm = crm.drop_duplicates()
print(crm.head())


print("missing dates:", crm["signup_date"].isna().sum(),
      "of", len(crm))
print("latest date:", crm["signup_date"].max())


print("missing lifetime values:",
      crm["lifetime_value"].isna().sum())


print(crm["state"].value_counts())


key = crm["email"].str.strip().str.lower()
print("rows:", len(crm), " unique emails:", key.nunique())


print(crm.loc[crm["postcode"] < 1000, ["state", "postcode"]])


crm = pd.read_csv("data/crm_export_messy.csv",
                  dtype={"postcode": str})

crm["email"] = crm["email"].str.strip().str.lower()

states = {"SOUTH AUSTRALIA": "SA", "VICTORIA": "VIC",
          "N.S.W.": "NSW"}
crm["state"] = (crm["state"].str.strip().str.upper()
                .replace(states))

raw = crm["signup_date"]
dates = pd.to_datetime(raw, format="%d/%m/%Y", errors="coerce")
iso = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce")
crm["signup_date"] = dates.fillna(iso)

crm["lifetime_value"] = pd.to_numeric(
    crm["lifetime_value"].str.replace(r"[$,]", "", regex=True))

crm = crm.drop_duplicates(subset="email", keep="first")
print(len(crm), "customers")


valid_states = {"SA", "VIC", "NSW", "QLD", "WA", "TAS",
                "NT", "ACT"}

assert crm["signup_date"].notna().all(), "unparsed dates"
assert crm["signup_date"].between("2023-07-01",
                                  "2026-06-30").all(), \
    "dates outside the trading period"
assert crm["lifetime_value"].notna().all(), "missing values"
assert crm["state"].isin(valid_states).all(), "unknown state"
assert crm["postcode"].str.fullmatch(r"\d{4}").all(), \
    "postcode not 4 digits"
assert crm["email"].is_unique, "duplicate emails"
assert crm["customer_id"].is_unique, "duplicate customer IDs"
print("all checks passed")
