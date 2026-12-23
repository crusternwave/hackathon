# Part D Guide (Person 4) — Reports, Data Management & Main Menu

**Covers:** Lines `1–16` and `374–533` of [code.py](../code.py) (Startup, CSV/JSON storage, Menu option **16**, and Menu loop **1–17**)  
**Goal:** Load and save data permanently in CSV & JSON files, generate monthly reports, and run the menu interface.

---

## Files Managed by `code.py`

| Data | File | Format | Functions |
|------|------|--------|-----------|
| Books | `books.csv` | CSV | `save_books()` / `load_books()` |
| Members | `members.json` | JSON | `save_members()` / `load_members()` |
| Transactions | `transactions.json` | JSON | `save_transactions()` / `load_transactions()` |

> **Before Running Demo:** Make sure the old `books.csv` (with `book_id`/`available_copies` headers) is removed or replaced before running `code.py`, because `load_books()` expects columns `id,title,author,category,price,copies,borrow_count` with integer `id`.

---

## Your Exact Code (`code.py`)

### Part 1: Imports & `__init__()` (Lines `1–16`)

```python
import csv
import json
import os
from datetime import date, timedelta


class Library:

    def __init__(self):
        self.books = []
        self.members = []
        self.transactions = []

        self.load_books()
        self.load_members()
        self.load_transactions()
```

### Part 2: Save/Load, Monthly Report, Menu & Startup (Lines `374–533`)

```python
    # ==================================
    # PART D (PERSON 4): REPORTS, DATA MANAGEMENT & MENU
    # ==================================

    # Save books in CSV
    def save_books(self):
        with open("books.csv", "w", newline="") as file:
            fields = ["id", "title", "author", "category",
                      "price", "copies", "borrow_count"]

            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.books)

    # Load books from CSV
    def load_books(self):
        if os.path.exists("books.csv"):
            with open("books.csv", "r") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    row["id"] = int(row["id"])
                    row["price"] = float(row["price"])
                    row["copies"] = int(row["copies"])
                    row["borrow_count"] = int(row["borrow_count"])

                    self.books.append(row)

    # Save members in JSON
    def save_members(self):
        with open("members.json", "w") as file:
            json.dump(self.members, file, indent=4)

    # Load members from JSON
    def load_members(self):
        if os.path.exists("members.json"):
            with open("members.json", "r") as file:
                self.members = json.load(file)

    # Save borrowing transactions in JSON
    def save_transactions(self):
        with open("transactions.json", "w") as file:
            json.dump(self.transactions, file, indent=4)

    # Load borrowing transactions from JSON
    def load_transactions(self):
        if os.path.exists("transactions.json"):
            with open("transactions.json", "r") as file:
                self.transactions = json.load(file)

    # Monthly library report
    def monthly_report(self):
        month = input("Enter Month (YYYY-MM): ")

        issued = 0
        returned = 0
        fine = 0

        for t in self.transactions:

            if t["issue_date"].startswith(month):
                issued += 1

            if (t["return_date"] is not None
                and t["return_date"].startswith(month)):

                returned += 1
                fine += t["fine"]

        print("\n===== MONTHLY LIBRARY REPORT =====")
        print("Month:", month)
        print("Books Issued:", issued)
        print("Books Returned:", returned)
        print("Fines Collected: Rs.", fine)

    # Main menu
    def menu(self):

        while True:

            print("\n========== LIBRARY MANAGEMENT ==========")
            print("1. Add Book")
            print("2. Display All Books")
            print("3. Search Book")
            print("4. Update Book")
            print("5. Unavailable Books")
            print("6. Category-wise Books")
            print("7. Register Member")
            print("8. Issue Book")
            print("9. Return Book")
            print("10. Top 3 Borrowed Books")
            print("11. Most Active Member")
            print("12. Total Overdue Fines")
            print("13. Average Borrowing Duration")
            print("14. Category-wise Statistics")
            print("15. Books Never Borrowed")
            print("16. Monthly Report")
            print("17. Exit")

            choice = int(input("Enter Your Choice: "))

            if choice == 1:
                self.add_book()

            elif choice == 2:
                self.display_books()

            elif choice == 3:
                self.search_book()

            elif choice == 4:
                self.update_book()

            elif choice == 5:
                self.unavailable_books()

            elif choice == 6:
                self.category_books()

            elif choice == 7:
                self.register_member()

            elif choice == 8:
                self.issue_book()

            elif choice == 9:
                self.return_book()

            elif choice == 10:
                self.top_books()

            elif choice == 11:
                self.active_member()

            elif choice == 12:
                self.total_fines()

            elif choice == 13:
                self.average_duration()

            elif choice == 14:
                self.category_statistics()

            elif choice == 15:
                self.never_borrowed()

            elif choice == 16:
                self.monthly_report()

            elif choice == 17:
                print("Thank you for using Library Management!")
                break

            else:
                print("Invalid Choice!")


# Create object and run program
library = Library()
library.menu()
```

---

## Function-by-Function Explanation
1. **`__init__()` (Lines `9–16`):** Initializes empty lists `self.books`, `self.members`, `self.transactions`, and automatically loads existing saved files at startup.
2. **`save_books()` & `load_books()` (Lines `379–400`):** Uses `csv.DictWriter` with `newline=""` to write `books.csv`, and `csv.DictReader` to reload books while converting `id`, `price`, `copies`, and `borrow_count` back to numeric types.
3. **`save_members()` & `load_members()` (Lines `403–411`):** Stores and reloads `self.members` as indented JSON in `members.json`.
4. **`save_transactions()` & `load_transactions()` (Lines `414–422`):** Stores and reloads `self.transactions` as indented JSON in `transactions.json`.
5. **`monthly_report()` (Lines `425–447`):** Prompts for `YYYY-MM`, uses `.startswith(month)` to count books issued, books returned, and fines collected in that month, and prints the report.
6. **`menu()` & Startup (Lines `450–533`):** Runs a `while True:` menu connecting options `1–17` to the methods in Parts A–D; `library = Library()` and `library.menu()` start the application.

---

## Short Script (What to Say)
> "I handled **Part D: Reports, Data Management & the Main Menu**. In `__init__()`, the program automatically loads saved data from `books.csv`, `members.json`, and `transactions.json`, using `os.path.exists()` so it works safely on the first run. Books use CSV via `DictWriter` and `DictReader` with numeric type conversions on load, while members and transactions use formatted JSON via `json.dump()` and `json.load()`. `monthly_report()` filters transactions by the `YYYY-MM` prefix to show monthly issues, returns, and fines. Finally, `menu()` ties all 17 options together inside a `while True` loop."

---

## Likely Viva Questions
1. **Why convert `id`, `price`, `copies`, and `borrow_count` after reading `books.csv`?**  
   CSV stores every value as text; converting them lets us compare and do math properly.
2. **Why pass `newline=""` when writing CSV?**  
   On Windows, it avoids blank lines being added between rows.
3. **Why check `os.path.exists()` before loading files?**  
   To prevent `FileNotFoundError` the first time the program runs.
4. **Why check `t["return_date"] is not None` before `.startswith(month)`?**  
   Issued books that aren't returned yet have `return_date = None`, and calling `.startswith()` on `None` causes an `AttributeError`.
