# Personal Expense Tracker (Python + SQLite + Tkinter)

Track daily expenses, filter/search them, and see a bar chart of spending by category —
same tech stack as your Employee Management System, so it should feel familiar.

## Files
- `database.py` — all SQL logic (commented)
- `app.py` — the GUI you run
- `expenses.db` — auto-created the first time you run the app

## How to run (VS Code)
1. Open this folder in VS Code (File → Open Folder)
2. Open a terminal (Terminal → New Terminal) — it should already be inside this folder
3. Install matplotlib (only needed once):
   ```
   pip install matplotlib
   ```
4. Run:
   ```
   python app.py
   ```

## Features
- Add / Update / Delete expenses (date, category, description, amount)
- Search by category or description
- Running **Total** shown at the bottom, updates live
- **View Spending Chart** button → bar chart of total spend per category

## New SQL concepts used here (beyond the Employee project)
| Concept | What it does |
|---|---|
| `SUM(amount)` | Adds up a column across matching rows — powers the Total and the chart |
| `GROUP BY category` | Buckets rows by category before summing — one bucket per category |
| `strftime('%Y-%m', date)` | Extracts just year+month from a date, so expenses can be grouped monthly |
| `BETWEEN ? AND ?` | Checks if a value falls within a range (used for date-range filtering in `database.py`, ready to wire into the UI if you want a "filter by month" feature) |

## For your report
- **Architecture:** Tkinter (UI) → `app.py` calls simple functions → `database.py` runs the actual SQL against SQLite.
- **Database design:** single table `expenses(id, date, category, description, amount)`
- Chart is rendered using `matplotlib`, embedded directly inside the Tkinter window via `FigureCanvasTkAgg` — worth mentioning since it shows Python library integration, not just SQL.

## Ideas to extend (optional, for extra marks)
- Add a monthly filter dropdown using the `BETWEEN` query already written in `database.py`
- Add a "Budget" per category and highlight in red when exceeded
- Export all expenses to CSV
- Add a pie chart view alongside the bar chart
