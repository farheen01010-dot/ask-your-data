import os
import re
import sqlite3

import pandas as pd
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-120b"
DB = "sales.db"

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)


def get_schema():
    """Read the CREATE TABLE statements straight from the database."""
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT sql FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    conn.close()
    return "\n\n".join(r[0] for r in rows)


SYSTEM_PROMPT = """You are a SQLite expert. Convert the user's question into ONE SQLite query.

Database schema:
{schema}

Rules:
- Return ONLY the SQL query. No explanation, no markdown.
- Use only the tables and columns in the schema.
- Only write SELECT queries.
- If the user asks to modify data (delete, update, insert, drop), return exactly:
  SELECT 'Unsupported: this assistant is read-only' AS message;
- Dates are stored as text in YYYY-MM-DD format. Use strftime() for month/year.
- orders.status is one of: 'Delivered', 'Cancelled', 'Returned'.
- Revenue means SUM(order_items.quantity * order_items.unit_price).
  Unless the user says otherwise, count revenue only from 'Delivered' orders.
- Use clear column aliases.
- If the user asks to modify data (delete, update, insert, drop), return exactly:
  SELECT 'Unsupported: this assistant is read-only' AS message;
"""


def question_to_sql(question, schema):
    """Send the question and schema to the LLM and return a SQL string."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(schema=schema)},
            {"role": "user", "content": question},
        ],
    )
    sql = response.choices[0].message.content.strip()
    # remove ```sql fences if the model adds them
    sql = re.sub(r"^```(?:sql)?|```$", "", sql, flags=re.MULTILINE).strip()
    return sql


def is_safe(sql):
    """Allow a single read-only SELECT (or WITH ... SELECT) and nothing else."""
    s = sql.strip().rstrip(";").lower()
    if ";" in s:
        return False
    if not (s.startswith("select") or s.startswith("with")):
        return False
    banned = ["insert", "update", "delete", "drop", "alter",
              "create", "attach", "pragma", "replace"]
    return not any(re.search(rf"\b{word}\b", s) for word in banned)


def run_sql(sql):
    """Run a query on a read-only connection and return a DataFrame."""
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


def main():
    if not os.getenv("GROQ_API_KEY"):
        print("GROQ_API_KEY not found. Add it to a .env file in this folder.")
        return

    schema = get_schema()
    print("Ask Your Data. Type a question, or 'quit' to exit.\n")

    while True:
        question = input("Question: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue

        try:
            sql = question_to_sql(question, schema)
            print(f"\nGenerated SQL:\n{sql}\n")

            if not is_safe(sql):
                print("Blocked: only read-only SELECT queries are allowed.\n")
                continue

            print(run_sql(sql).to_string(index=False))
            print()
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()