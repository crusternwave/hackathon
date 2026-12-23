# Part B Guide (Person 2) — Borrowing Management

**Covers:** Lines `130–260` of [code.py](../code.py) (Menu options **7–9**)  
**Goal:** Register library members, issue books with 14-day due dates, process returns, and calculate overdue fines.

---

## What Data Structures You Manage
1. **Member dictionary** (`self.members`, saved to `members.json`):
```python
{"id": 1, "name": "Aarav"}
```

2. **Transaction dictionary** (`self.transactions`, saved to `transactions.json`):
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

## Your Exact Code (`code.py`, Lines `130–260`)

```python
    # ==================================
    # PART B (PERSON 2): BORROWING MANAGEMENT
    # ==================================

    # 1. Register members
    def register_member(self):
        mid = int(input("Enter Member ID: "))

        for member in self.members:
            if member["id"] == mid:
                print("Member already exists!")
                return

        name = input("Enter Member Name: ")

        member = {
            "id": mid,
            "name": name
        }

        self.members.append(member)
        self.save_members()

        print("Member registered successfully!")

    # 2, 3 and 4. Issue books
    def issue_book(self):
        mid = int(input("Enter Member ID: "))
        bid = int(input("Enter Book ID: "))

        member = None
        book = None

        for m in self.members:
            if m["id"] == mid:
                member = m

        for b in self.books:
            if b["id"] == bid:
                book = b

        if member is None:
            print("Member not registered!")
            return

        if book is None:
            print("Book not found!")
            return

        if book["copies"] <= 0:
            print("Book is not available!")
            return

        # Check for an existing issue of the same book
        for t in self.transactions:
            if (t["member_id"] == mid
                and t["book_id"] == bid
                and t["status"] == "Issued"):

                print("This member already has this book!")
                return

        issue_date = date.today()
        due_date = issue_date + timedelta(days=14)

        transaction = {
            "member_id": mid,
            "book_id": bid,
            "issue_date": str(issue_date),
            "due_date": str(due_date),
            "return_date": None,
            "status": "Issued",
            "fine": 0,
            "duration": 0
        }

        self.transactions.append(transaction)

        book["copies"] -= 1
        book["borrow_count"] += 1

        self.save_books()
        self.save_transactions()

        print("Book issued successfully!")
        print("Issue Date:", issue_date)
        print("Due Date:", due_date)

    # 5 and 6. Return book and calculate fine
    def return_book(self):
        mid = int(input("Enter Member ID: "))
        bid = int(input("Enter Book ID: "))

        for t in self.transactions:

            if (t["member_id"] == mid
                and t["book_id"] == bid
                and t["status"] == "Issued"):

                return_date = date.today()
                due_date = date.fromisoformat(t["due_date"])
                issue_date = date.fromisoformat(t["issue_date"])

                overdue = (return_date - due_date).days

                if overdue < 0:
                    overdue = 0

                fine = overdue * 5

                duration = (return_date - issue_date).days

                t["return_date"] = str(return_date)
                t["status"] = "Returned"
                t["fine"] = fine
                t["duration"] = duration

                for book in self.books:
                    if book["id"] == bid:
                        book["copies"] += 1

                self.save_books()
                self.save_transactions()

                print("Book returned successfully!")
                print("Return Date:", return_date)
                print("Overdue Days:", overdue)
                print("Fine: Rs.", fine)
                return

        print("No active borrowing record found!")
```

---

## Function-by-Function Explanation
1. **`register_member()` (Lines `135–153`):** Checks for duplicate Member IDs, stores `{"id": mid, "name": name}` in `self.members`, and saves to `members.json`.
2. **`issue_book()` (Lines `156–216`):**
   - Checks **4 rules:** member is registered, book exists, `copies > 0`, and the member does not already have this same book issued.
   - Sets `issue_date = date.today()` and `due_date = issue_date + timedelta(days=14)`.
   - Appends the new transaction with `status = "Issued"`, decreases `book["copies"]` by `1`, increases `book["borrow_count"]` by `1`, and saves both `books.csv` and `transactions.json`.
3. **`return_book()` (Lines `219–260`):**
   - Finds the active transaction (`status == "Issued"`).
   - Uses `date.fromisoformat()` to convert date strings back into `date` objects.
   - Calculates `overdue = max(0, (return_date - due_date).days)`, `fine = overdue * 5` (Rs. 5/day), and `duration = (return_date - issue_date).days`.
   - Marks the transaction `"Returned"`, adds `1` copy back to the book, and saves both files.

---

## Short Script (What to Say)
> "I handled **Part B: Borrowing Management** (menu options 7–9). `register_member()` adds unique members to `members.json`. In `issue_book()`, we verify the member, book, available copies, and make sure there is no duplicate active issue; then we record today's date, set a 14-day due date, reduce copies by 1, and increment `borrow_count`. In `return_book()`, we calculate overdue days, multiply by Rs. 5 per day for the fine, compute borrowing duration, mark the record as `'Returned'`, and restore the copy count."

---

## Likely Viva Questions
1. **How do you prevent issuing an out-of-stock book?**  
   With `if book["copies"] <= 0: print("Book is not available!"); return`.
2. **How do you avoid a negative fine on early returns?**  
   With `if overdue < 0: overdue = 0`, so `fine` becomes `0`.
3. **Why use `date.fromisoformat()`?**  
   Because JSON stores dates as strings, and subtraction requires `date` objects.
4. **Why save two files when issuing/returning?**  
   Because both the book copy count (`books.csv`) and transaction log (`transactions.json`) are updated.
