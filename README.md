![alt text](dashboard.png.png)

# Ask Your Data: AI SQL Assistant + Power BI Dashboard

Ask questions about sales data in plain English. An LLM turns each question into a SQL query, runs it safely on a database, and returns the result. The same data feeds a Power BI dashboard for a fixed overview.

![Dashboard](images/dashboard.png)

## What it does

- **Natural language to SQL:** type "What are the top 5 products by revenue?" and get a table back.
- **Safe by design:** only read-only SELECT queries can run (see Safety below).
- **Power BI dashboard:** KPI cards, revenue trend, category and region breakdowns, top products, and slicers.
- **Validated numbers:** total revenue in SQL (12,537,324) matches the Power BI Revenue measure (12.54M).

## Tech stack

| Layer | Tools |
|---|---|
| Database | SQLite |
| Language | Python (pandas, sqlite3) |
| AI | Groq API, `openai/gpt-oss-120b` |
| Dashboard | Power BI Desktop (DAX measures, relationships) |
| Editor | VS Code |

## Data model

Four linked tables with synthetic e-commerce data (about 200 customers, 16 products, 2,000 orders, Jan 2025 to Nov 2026):

```
customers (1) ----< orders (1) ----< order_items >---- (1) products
```

Revenue is defined as `quantity * unit_price` for **Delivered** orders only. Cancelled and returned orders are excluded.

## Project structure

```
ask-your-data/
├── generate_data.py      # builds sales.db with sample data
├── run_query.py          # run a SQL query from the terminal
├── ask_data.py           # the AI assistant (question -> SQL -> result)
├── test_safety.py        # proves unsafe queries are blocked
├── export_csv.py         # exports tables for Power BI
├── Sales Dashboard.pbix  # Power BI report
├── images/dashboard.png  # dashboard screenshot
└── requirements.txt
```

## Setup

```bash
git clone https://github.com/<your-username>/ask-your-data.git
cd ask-your-data
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your key (get one free at console.groq.com):

```
GROQ_API_KEY=your_key_here
```

Build the database and start the assistant:

```bash
python generate_data.py
python ask_data.py
```

## Example questions

- How many customers are in each region?
- What are the top 5 products by revenue?
- Show monthly revenue for 2026
- Which city has the highest revenue from Electronics?

## How the AI layer works

1. The database schema is read automatically and sent to the LLM.
2. A system prompt sets the rules: SQLite syntax, date format, status values, and the revenue definition.
3. The model returns one SQL query (`temperature=0` for consistent output).
4. The query is checked, then executed on a read-only connection.

## Safety

Two independent layers protect the data:

1. **Query validation:** `is_safe()` accepts only a single SELECT (or WITH ... SELECT) and rejects keywords such as DROP, DELETE, UPDATE and INSERT.
2. **Read-only connection:** the database opens in `mode=ro`, so writes fail even if validation is bypassed.

`test_safety.py` checks both layers. A request like "delete all cancelled orders" never changes the data.

## Power BI dashboard

Built from the same data, with these DAX measures:

- Revenue, Total Orders, Avg Order Value, Units Sold (all filtered to Delivered orders)

Visuals: KPI cards, monthly revenue trend, revenue by category (donut), revenue by region, top 5 products, and slicers for category, region and date.

## Opening the dashboard
1. Install Power BI Desktop (Windows).
2. Open `Sales Dashboard.pbix`.
3. If it asks for data, go to Transform data > Data source settings
   and point the four CSV sources to the `powerbi_data` folder.

## What I learned

- Writing SQL by hand: SELECT, WHERE, GROUP BY, multi-table JOINs, date functions
- Prompting an LLM for reliable structured output (schema in the prompt, explicit business rules)
- Layering safety controls around AI-generated code
- Modeling relationships and writing DAX measures in Power BI
- Cross-checking results between two tools to catch errors

## Future improvements

- Add a test set of questions with expected SQL to measure accuracy
- Show the answer as a chart, not only a table
- Add a simple web interface (Streamlit)
- Connect Power BI directly to a server database instead of CSV exports
