import sqlite3
from datetime import datetime

class ExpenseTracker:
    def __init__(self):
        self.conn = sqlite3.connect("expenses.db")
        self.cursor = self.conn.cursor()

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            amount REAL,
            category TEXT,
            description TEXT
        )
        """)

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS budget(
            id INTEGER PRIMARY KEY,
            amount REAL
        )
        """)

        self.conn.commit()

    def add_expense(self):
        amount = float(input("Amount: ₹"))
        category = input("Category: ")
        description = input("Description: ")
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.cursor.execute(
            "INSERT INTO expenses(date,amount,category,description) VALUES(?,?,?,?)",
            (date, amount, category, description)
        )

        self.conn.commit()
        print("Expense added successfully.")

    def view_expenses(self):
        self.cursor.execute("SELECT * FROM expenses")
        rows = self.cursor.fetchall()

        if not rows:
            print("No expenses found.")
            return

        print("\nID | Date | Amount | Category | Description")
        print("-" * 70)

        for row in rows:
            print(
                f"{row[0]} | {row[1]} | ₹{row[2]:.2f} | {row[3]} | {row[4]}"
            )

    def search_expense(self):
        keyword = input("Enter keyword/category: ")

        self.cursor.execute("""
        SELECT * FROM expenses
        WHERE category LIKE ?
        OR description LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%"))

        rows = self.cursor.fetchall()

        if not rows:
            print("No matching expenses found.")
            return

        for row in rows:
            print(row)

    def edit_expense(self):
        expense_id = int(input("Enter Expense ID: "))

        self.cursor.execute(
            "SELECT * FROM expenses WHERE id=?",
            (expense_id,)
        )

        expense = self.cursor.fetchone()

        if not expense:
            print("Expense not found.")
            return

        amount = float(input("New Amount: ₹"))
        category = input("New Category: ")
        description = input("New Description: ")

        self.cursor.execute("""
        UPDATE expenses
        SET amount=?, category=?, description=?
        WHERE id=?
        """, (amount, category, description, expense_id))

        self.conn.commit()
        print("Expense updated.")

    def delete_expense(self):
        expense_id = int(input("Enter Expense ID to delete: "))

        self.cursor.execute(
            "DELETE FROM expenses WHERE id=?",
            (expense_id,)
        )

        self.conn.commit()
        print("Expense deleted.")

    def set_budget(self):
        budget = float(input("Enter Monthly Budget: ₹"))

        self.cursor.execute("DELETE FROM budget")
        self.cursor.execute(
            "INSERT INTO budget(id, amount) VALUES(1, ?)",
            (budget,)
        )

        self.conn.commit()

        print("Budget saved.")

    def budget_status(self):
        self.cursor.execute("SELECT amount FROM budget WHERE id=1")
        result = self.cursor.fetchone()

        if not result:
            print("Budget not set.")
            return

        budget = result[0]

        self.cursor.execute(
            "SELECT SUM(amount) FROM expenses"
        )

        total = self.cursor.fetchone()[0]

        if total is None:
            total = 0

        remaining = budget - total

        print("\nBudget Report")
        print(f"Budget    : ₹{budget:.2f}")
        print(f"Spent     : ₹{total:.2f}")
        print(f"Remaining : ₹{remaining:.2f}")

        if remaining < 0:
            print("⚠ Budget exceeded!")

    def category_summary(self):
        self.cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
        """)

        rows = self.cursor.fetchall()

        print("\nCategory Summary")
        print("-" * 30)

        for category, total in rows:
            print(f"{category:<15} ₹{total:.2f}")

    def statistics(self):
        self.cursor.execute("""
        SELECT
            MAX(amount),
            MIN(amount),
            AVG(amount),
            SUM(amount)
        FROM expenses
        """)

        max_exp, min_exp, avg_exp, total = self.cursor.fetchone()

        if total is None:
            print("No expenses available.")
            return

        print("\nExpense Statistics")
        print(f"Highest Expense : ₹{max_exp:.2f}")
        print(f"Lowest Expense  : ₹{min_exp:.2f}")
        print(f"Average Expense : ₹{avg_exp:.2f}")
        print(f"Total Expense   : ₹{total:.2f}")

    def monthly_report(self):
        month = input("Enter Month (MM): ")
        year = input("Enter Year (YYYY): ")

        self.cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        WHERE strftime('%m', date)=?
        AND strftime('%Y', date)=?
        GROUP BY category
        """, (month, year))

        rows = self.cursor.fetchall()

        if not rows:
            print("No data found.")
            return

        print(f"\nReport for {month}/{year}")

        grand_total = 0

        for category, total in rows:
            grand_total += total
            print(f"{category:<15} ₹{total:.2f}")

        print("-" * 30)
        print(f"Total : ₹{grand_total:.2f}")

    def close(self):
        self.conn.close()


def main():
    tracker = ExpenseTracker()

    while True:
        print("\n===== EXPENSE TRACKER =====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Search Expense")
        print("4. Edit Expense")
        print("5. Delete Expense")
        print("6. Set Budget")
        print("7. Budget Status")
        print("8. Category Summary")
        print("9. Statistics")
        print("10. Monthly Report")
        print("11. Exit")

        choice = input("Enter Choice: ")

        if choice == "1":
            tracker.add_expense()

        elif choice == "2":
            tracker.view_expenses()

        elif choice == "3":
            tracker.search_expense()

        elif choice == "4":
            tracker.edit_expense()

        elif choice == "5":
            tracker.delete_expense()

        elif choice == "6":
            tracker.set_budget()

        elif choice == "7":
            tracker.budget_status()

        elif choice == "8":
            tracker.category_summary()

        elif choice == "9":
            tracker.statistics()

        elif choice == "10":
            tracker.monthly_report()

        elif choice == "11":
            tracker.close()
            print("Thank you for using Expense Tracker!")
            break

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
