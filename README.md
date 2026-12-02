# AI for Analysts: companion files

Free practice files for the book **AI for Analysts: Using Large Language Models to Write SQL, Clean Data and Draft Reports, and How to Catch Them When They're Wrong** by Mathew Kariuki.

Every example in the book uses Saltbush Outfitters, a fictional online outdoor-gear retailer in Adelaide. This repository holds its database, the messy files the book cleans, the survey comments it categorises, every query and code example from the book, the prompt library, and the checking scripts and templates, so you can follow along and reuse them at work.

## Download

Click the green **Code** button above, then **Download ZIP**. Unzip it somewhere sensible, such as your Documents folder.

## What's here

| Path | What it is |
| --- | --- |
| `data/saltbush.db` | The practice database (SQLite): orders, order_items, products, customers, returns, email_optouts |
| `data/*.csv` | The same tables as CSV files |
| `data/crm_export_messy.csv` | A messy CRM export (Chapters 2, 6 and 12) |
| `data/survey_comments.csv` | 87 customer survey comments (Chapter 7) |
| `data/model_labels.jsonl`, `data/reviewer_labels.csv` | A model's labels and a human reviewer's labels for those comments (Chapter 7) |
| `data/may_june_orders.xlsx` | Workbook with the SUMIFS date trap and its fix (Chapter 8) |
| `book_code/` | Every query and code example, chapter by chapter (`chNN.sql`, `chNN.py`) |
| `prompts/` | The prompt library (Appendix A), the Saltbush context block and the SQL rules |
| `scripts/check_numbers.py` | Checks the numbers in a drafted report against a summary table (Chapters 11 and 13) |
| `scripts/checks.py` | Reconciliation, row-count, merge, missing-value and known-answer helpers (Chapter 12) |
| `templates/team_ai_guideline.docx` | A one-page team guideline for using AI tools, to adapt |
| `templates/verification_checklist.pdf` | A printable one-page reference of the checks in the book |
| `make_data.py` | Regenerates the database and CSV files (fixed seed, so the numbers match the book) |

## Quick start

1. Install Python, then run:

   ```
   pip install -r requirements.txt
   ```

2. In VS Code, choose **File > Open Folder** and open this folder.
3. Run any chapter's code from this folder, for example:

   ```
   python book_code/ch06.py
   ```

   Or try a query straight away:

   ```python
   import sqlite3
   import pandas as pd
   con = sqlite3.connect("data/saltbush.db")
   print(pd.read_sql("SELECT channel, COUNT(*) AS orders FROM orders GROUP BY channel", con))
   ```

To run the SQL on its own, open `data/saltbush.db` in any SQLite tool (DB Browser for SQLite is free) and paste a query from `book_code/chNN.sql`.

Paths such as `data/saltbush.db` assume this folder is your working directory. Examples that write files save them to an `output` folder.

Tested with Python 3.13, pandas 3.0 and SQLite 3.45.

## Get the book

- **Paperback:** [Amazon.com](https://www.amazon.com/dp/B0HT7SC2N8) · [Amazon.com.au](https://www.amazon.com.au/dp/B0HT7SC2N8)
- **Kindle:** [Amazon.com](https://www.amazon.com/dp/B0H3R847L6) · [Amazon.com.au](https://www.amazon.com.au/dp/B0H3R847L6)

## About

Saltbush Outfitters and every person, email address and business in its data are fictional. The data, code, prompts and templates are free to use for learning and at work. The book itself is © 2026 Mathew Kariuki.

Spotted a problem with an example or the data? Please open an issue.
