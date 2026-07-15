"""
app.py
-------
Personal Expense Tracker GUI.
Run with:  python app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import ExpenseDB
import datetime

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DEFAULT_CATEGORIES = ["Food", "Travel", "Rent", "Shopping", "Bills",
                      "Entertainment", "Health", "Education", "Other"]


class ExpenseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("920x600")
        self.root.configure(bg="#f2f4f7")

        self.db = ExpenseDB()
        self.selected_id = None

        self.build_form()
        self.build_table()
        self.build_buttons()
        self.build_total_bar()
        self.refresh_table()

    # ---------------- FORM ----------------
    def build_form(self):
        frame = tk.LabelFrame(self.root, text="Expense Details", bg="#f2f4f7",
                               font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        frame.place(x=15, y=15, width=890, height=110)

        tk.Label(frame, text="Date (YYYY-MM-DD)", bg="#f2f4f7").grid(row=0, column=0, sticky="w", padx=8)
        self.date_entry = tk.Entry(frame, width=18)
        self.date_entry.grid(row=1, column=0, padx=8, pady=(0, 6))
        self.date_entry.insert(0, datetime.date.today().isoformat())

        tk.Label(frame, text="Category", bg="#f2f4f7").grid(row=0, column=1, sticky="w", padx=8)
        self.category_box = ttk.Combobox(frame, values=DEFAULT_CATEGORIES, width=18)
        self.category_box.grid(row=1, column=1, padx=8, pady=(0, 6))

        tk.Label(frame, text="Description", bg="#f2f4f7").grid(row=0, column=2, sticky="w", padx=8)
        self.desc_entry = tk.Entry(frame, width=30)
        self.desc_entry.grid(row=1, column=2, padx=8, pady=(0, 6))

        tk.Label(frame, text="Amount (Rs.)", bg="#f2f4f7").grid(row=0, column=3, sticky="w", padx=8)
        self.amount_entry = tk.Entry(frame, width=15)
        self.amount_entry.grid(row=1, column=3, padx=8, pady=(0, 6))

    # ---------------- TABLE ----------------
    def build_table(self):
        columns = ("id", "date", "category", "description", "amount")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=13)

        headings = {"id": "ID", "date": "Date", "category": "Category",
                    "description": "Description", "amount": "Amount (Rs.)"}
        widths = {"id": 40, "date": 100, "category": 120, "description": 340, "amount": 110}

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col],
                              anchor="center" if col != "description" else "w")

        self.tree.place(x=15, y=135, width=890, height=280)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    # ---------------- BUTTONS ----------------
    def build_buttons(self):
        bar = tk.Frame(self.root, bg="#f2f4f7")
        bar.place(x=15, y=425, width=890, height=45)

        tk.Button(bar, text="Add", width=10, bg="#2f80ed", fg="white",
                  command=self.add_expense).pack(side="left", padx=4)
        tk.Button(bar, text="Update", width=10, bg="#f2994a", fg="white",
                  command=self.update_expense).pack(side="left", padx=4)
        tk.Button(bar, text="Delete", width=10, bg="#eb5757", fg="white",
                  command=self.delete_expense).pack(side="left", padx=4)
        tk.Button(bar, text="Clear", width=10, command=self.clear_form).pack(side="left", padx=4)

        tk.Label(bar, text="Search:", bg="#f2f4f7").pack(side="left", padx=(20, 4))
        self.search_entry = tk.Entry(bar, width=16)
        self.search_entry.pack(side="left")
        tk.Button(bar, text="Go", width=5, command=self.search_expense).pack(side="left", padx=4)
        tk.Button(bar, text="Show All", command=self.refresh_table).pack(side="left", padx=4)

        tk.Button(bar, text="View Spending Chart", bg="#27ae60", fg="white",
                  command=self.show_chart).pack(side="right", padx=4)

    def build_total_bar(self):
        self.total_label = tk.Label(self.root, text="Total: Rs. 0.00",
                                     bg="#f2f4f7", font=("Segoe UI", 12, "bold"), fg="#2f80ed")
        self.total_label.place(x=15, y=480)

    # ---------------- ACTIONS ----------------
    def get_form_values(self):
        return {
            "date": self.date_entry.get().strip(),
            "category": self.category_box.get().strip(),
            "description": self.desc_entry.get().strip(),
            "amount": self.amount_entry.get().strip(),
        }

    def add_expense(self):
        v = self.get_form_values()
        if not v["category"] or not v["amount"]:
            messagebox.showwarning("Missing info", "Category and Amount are required.")
            return
        try:
            amount = float(v["amount"])
        except ValueError:
            messagebox.showerror("Invalid amount", "Amount must be a number.")
            return

        self.db.add_expense(v["date"], v["category"], v["description"], amount)
        self.clear_form()
        self.refresh_table()

    def update_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Click a row in the table first.")
            return
        v = self.get_form_values()
        try:
            amount = float(v["amount"])
        except ValueError:
            messagebox.showerror("Invalid amount", "Amount must be a number.")
            return

        self.db.update_expense(self.selected_id, v["date"], v["category"],
                                v["description"], amount)
        self.clear_form()
        self.refresh_table()

    def delete_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Click a row in the table first.")
            return
        if messagebox.askyesno("Confirm", "Delete this expense?"):
            self.db.delete_expense(self.selected_id)
            self.clear_form()
            self.refresh_table()

    def search_expense(self):
        keyword = self.search_entry.get().strip()
        rows = self.db.search_expenses(keyword) if keyword else self.db.get_all_expenses()
        self.fill_table(rows)

    def refresh_table(self):
        rows = self.db.get_all_expenses()
        self.fill_table(rows)
        self.total_label.config(text=f"Total: Rs. {self.db.get_total():,.2f}")

    def fill_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", "end", values=(
                row["id"], row["date"], row["category"], row["description"],
                f"{row['amount']:.2f}"))

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_id = int(values[0])

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, values[1])
        self.category_box.set(values[2])
        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, values[3])
        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, values[4])

    def clear_form(self):
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.date.today().isoformat())
        self.category_box.set("")
        self.desc_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.selected_id = None
        self.tree.selection_remove(self.tree.selection())

    # ---------------- CHART ----------------
    def show_chart(self):
        rows = self.db.get_total_by_category()
        if not rows:
            messagebox.showinfo("No data", "Add some expenses first.")
            return

        chart_win = tk.Toplevel(self.root)
        chart_win.title("Spending by Category")
        chart_win.geometry("600x450")

        categories = [row["category"] for row in rows]
        totals = [row["total"] for row in rows]

        fig = Figure(figsize=(5.5, 4.2), dpi=100)
        ax = fig.add_subplot(111)
        bars = ax.bar(categories, totals, color="#2f80ed")
        ax.set_title("Total Spending by Category")
        ax.set_ylabel("Amount (Rs.)")
        ax.tick_params(axis='x', rotation=30)
        for bar_item in bars:
            height = bar_item.get_height()
            ax.annotate(f"{height:.0f}", (bar_item.get_x() + bar_item.get_width() / 2, height),
                        ha="center", va="bottom", fontsize=8)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=chart_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseApp(root)
    root.mainloop()
