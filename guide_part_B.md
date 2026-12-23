# Part B Guide — Borrowing Management (`code.py`)

**Covers:** Lines `183–314` of [code.py](code.py) (Menu options **7–9**)  
**Goal:** Register library members, issue books with due dates, process returns, and calculate overdue fines.

---

## What Data Structures Are Used?

1. **Member dictionary** (in `self.members`, saved to `members.json`):
```python
{"id": 1, "name": "Aarav"}
```

2. **Transaction dictionary** (in `self.transactions`, saved to `transactions.json`):
```python
{
    "member_id": 1,
    "book_id": 101,
    "issue_date": "2026-12-23",
    "due_date": "2027-01-06",
    "return_date": None,
    "status": "Issued",
    "fine": 0,
    "duration": 0
}
```

---

## Function-by-Function Explanation

### 1. `register_member()` — Lines `187–206`
- Reads Member ID (`int`).
- Loops through `self.members` to prevent duplicate Member IDs.
- Reads Member Name, creates a dictionary, appends it to `self.members`, and calls `self.save_members()` (`members.json`).

### 2. `issue_book()` — Lines `208–269`
- Reads Member ID and Book ID.
- Searches `self.members` and `self.books` to find the matching member and book.
- Runs **4 safety checks** before issuing:
  1. `member is None` → `"Member not registered!"`
  2. `book is None` → `"Book not found!"`
  3. `book["copies"] <= 0` → `"Book is not available!"`
  4. Duplicate active check → loops through `self.transactions` and blocks if the same member already has the same book with `status == "Issued"`.
- Calculates dates automatically:
  - `issue_date = date.today()`
  - `due_date = issue_date + timedelta(days=14)` (14-day borrowing limit)
- Creates the transaction dictionary (`status = "Issued"`, `return_date = None`, `fine = 0`, `duration = 0`) and appends it to `self.transactions`.
- Updates the book:
  - `book["copies"] -= 1`
  - `book["borrow_count"] += 1`
- Calls both `self.save_books()` and `self.save_transactions()`.

### 3. `return_book()` — Lines `271–314`
- Reads Member ID and Book ID.
- Searches `self.transactions` for the matching active record (`status == "Issued"`).
- Converts stored date strings back into `date` objects using `date.fromisoformat()`.
- Computes:
  - `overdue = (return_date - due_date).days` (sets `overdue = 0` if negative, meaning returned early or on time)
  - `fine = overdue * 5` (Rs. 5 per late day)
  - `duration = (return_date - issue_date).days`
- Updates the transaction (`return_date`, `status = "Returned"`, `fine`, `duration`).
- Adds 1 copy back to the matching book (`book["copies"] += 1`).
- Calls `self.save_books()` and `self.save_transactions()`, then prints the return receipt.

---

## Key Python Concepts Used
- `datetime.date.today()` and `timedelta(days=14)` for date math
- `date.fromisoformat()` to convert `"YYYY-MM-DD"` strings back to `date` objects
- Subtracting two dates gives a `timedelta`, and `.days` extracts the integer day count
- Cross-checking between `self.members`, `self.books`, and `self.transactions`

---

## Short Script (What to Say)
> "Part B handles the complete borrowing lifecycle. First, `register_member()` adds unique members to `members.json`. In `issue_book()`, we verify the member is registered, the book exists, copies are available, and the member doesn't already hold that book; then we assign today's date and a 14-day due date, reduce copies by 1, and increase `borrow_count` by 1. In `return_book()`, we calculate overdue days by subtracting `due_date` from `return_date`, charge Rs. 5 per late day, record the borrowing duration, mark the transaction as `'Returned'`, and restore the copy count."

---

## Likely Viva Questions
1. **How do you prevent a book from being issued when out of stock?**  
   With `if book["copies"] <= 0: print("Book is not available!"); return`.
2. **How do you prevent a negative fine when a book is returned early?**  
   With `if overdue < 0: overdue = 0`, so `fine = overdue * 5` becomes `0`.
3. **Why convert `due_date` using `date.fromisoformat()`?**  
   JSON stores dates as plain text strings, and Python can only subtract `date` objects, not strings.
4. **Why do both `issue_book()` and `return_book()` save two files?**  
   Because both the book's copy count (`books.csv`) and the transaction record (`transactions.json`) change.
