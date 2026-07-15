"""
database.py
------------
All SQL / database logic for the Personal Expense Tracker.
Same style as your Employee Management System — SQLite (one file, no setup),
every query commented so it doubles as SQL practice.

Table design:
    expenses(id, date, category, description, amount)
"""

import sqlite3

DB_NAME = "expenses.db"


class ExpenseDB:
    def __init__(self, db_name=DB_NAME):
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        """
        One row = one expense entry.
        'amount REAL' means it stores decimal numbers (e.g. 149.50).
        """
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                date        TEXT NOT NULL,
                category    TEXT NOT NULL,
                description TEXT,
                amount      REAL NOT NULL
            )
        """)
        self.conn.commit()

    # ---------- CREATE ----------
    def add_expense(self, date, category, description, amount):
        self.cursor.execute("""
            INSERT INTO expenses (date, category, description, amount)
            VALUES (?, ?, ?, ?)
        """, (date, category, description, amount))
        self.conn.commit()
        return self.cursor.lastrowid

    # ---------- READ ----------
    def get_all_expenses(self):
        """ORDER BY date DESC -> most recent expense shown first."""
        self.cursor.execute("SELECT * FROM expenses ORDER BY date DESC, id DESC")
        return self.cursor.fetchall()

    def get_expense_by_id(self, expense_id):
        self.cursor.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
        return self.cursor.fetchone()

    def search_expenses(self, keyword):
        """Search by category or description text."""
        pattern = f"%{keyword}%"
        self.cursor.execute("""
            SELECT * FROM expenses
            WHERE category LIKE ? OR description LIKE ?
            ORDER BY date DESC
        """, (pattern, pattern))
        return self.cursor.fetchall()

    def filter_by_category(self, category):
        self.cursor.execute("""
            SELECT * FROM expenses WHERE category = ? ORDER BY date DESC
        """, (category,))
        return self.cursor.fetchall()

    def filter_by_date_range(self, start_date, end_date):
        """
        BETWEEN ? AND ?  ->  inclusive range check.
        Dates work as plain text comparison as long as you always use
        YYYY-MM-DD format (that's why the form defaults to it).
        """
        self.cursor.execute("""
            SELECT * FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY date DESC
        """, (start_date, end_date))
        return self.cursor.fetchall()

    # ---------- UPDATE ----------
    def update_expense(self, expense_id, date, category, description, amount):
        self.cursor.execute("""
            UPDATE expenses
            SET date = ?, category = ?, description = ?, amount = ?
            WHERE id = ?
        """, (date, category, description, amount, expense_id))
        self.conn.commit()
        return self.cursor.rowcount

    # ---------- DELETE ----------
    def delete_expense(self, expense_id):
        self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()
        return self.cursor.rowcount

    # ---------- SUMMARY / AGGREGATE QUERIES ----------
    def get_total(self):
        """SUM() adds up a column across all matching rows."""
        self.cursor.execute("SELECT SUM(amount) AS total FROM expenses")
        row = self.cursor.fetchone()
        return row["total"] or 0.0

    def get_total_by_category(self):
        """
        GROUP BY category  ->  bucket rows by category, then SUM() each bucket.
        This single query is what powers the pie/bar chart.
        """
        self.cursor.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
        """)
        return self.cursor.fetchall()

    def get_monthly_totals(self):
        """
        strftime('%Y-%m', date)  ->  extracts just the year+month from a date,
        so we can group all expenses in the same month together.
        """
        self.cursor.execute("""
            SELECT strftime('%Y-%m', date) AS month, SUM(amount) AS total
            FROM expenses
            GROUP BY month
            ORDER BY month
        """)
        return self.cursor.fetchall()

    def get_distinct_categories(self):
        self.cursor.execute("SELECT DISTINCT category FROM expenses ORDER BY category")
        return [row["category"] for row in self.cursor.fetchall()]

    def close(self):
        self.conn.close()
