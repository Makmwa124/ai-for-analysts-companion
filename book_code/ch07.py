# Chapter 7 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

survey = pd.read_csv("data/survey_comments.csv")
print(len(survey), "comments")
for c in survey["comment"].head(4):
    print(c)


phone = r"\b04\d{2}\s?\d{3}\s?\d{3}\b"
email = r"[\w.+-]+@[\w-]+\.[\w.]+"

hits = survey["comment"].str.contains(f"{phone}|{email}")
for c in survey.loc[hits, "comment"]:
    print(c)

survey["comment"] = (survey["comment"]
                     .str.replace(phone, "[phone]", regex=True)
                     .str.replace(email, "[email]", regex=True))


import json

with open("data/model_labels.jsonl") as f:
    labels = pd.DataFrame([json.loads(line) for line in f])

allowed = {"Delivery", "Sizing & fit", "Product quality",
           "Price & value", "Customer service", "Website & app",
           "Praise", "Other"}

missing = set(survey["response_id"]) - set(labels["id"])
extra = set(labels["id"]) - set(survey["response_id"])
bad = labels.loc[~labels["category"].isin(allowed), "category"]
print("missing:", len(missing), " extra:", len(extra),
      " invalid:", len(bad), " duplicated:",
      labels["id"].duplicated().sum())


reviewer = pd.read_csv("data/reviewer_labels.csv")
both = reviewer.merge(labels, left_on="response_id",
                      right_on="id", validate="one_to_one")
agree = both["reviewer_label"] == both["category"]
print(f"agreement: {agree.mean():.1%}")


from sklearn.metrics import cohen_kappa_score

kappa = cohen_kappa_score(both["reviewer_label"],
                          both["category"])
print(f"kappa: {kappa:.2f}")


import textwrap

cols = ["response_id", "reviewer_label", "category"]
diff = both.loc[~agree, cols].merge(
    survey[["response_id", "comment"]], on="response_id")
for row in diff.itertuples():
    print(f"{row.response_id} reviewer={row.reviewer_label}, "
          f"model={row.category}")
    print(textwrap.fill(row.comment, 60, initial_indent="  ",
                        subsequent_indent="  "))


summary = (labels["category"].value_counts()
           .rename_axis("category").reset_index(name="comments"))
summary["share"] = (summary["comments"]
                    / summary["comments"].sum()).round(3)
print(summary.to_string(index=False))
