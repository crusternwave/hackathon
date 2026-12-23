# Part C Guide (Person 3) — Library Analytics

**Covers:** Lines `262–372` of [code.py](../code.py) (Menu options **10–15**)  
**Goal:** Analyze books, members, and transactions to produce six summary insights.

---

## Your Exact Code (`code.py`, Lines `262–372`)

```python
    # ==================================
    # PART C (PERSON 3): LIBRARY ANALYTICS
    # ==================================

    # 1. Top 3 most borrowed books
    def top_books(self):
        temp = self.books.copy()

        temp.sort(key=lambda b: b["borrow_count"], reverse=True)

        print("\nTop 3 Most Borrowed Books:")

        for book in temp[:3]:
            print(book["title"], "-", book["borrow_count"])

    # 2. Most active member
    def active_member(self):
        if len(self.members) == 0:
            print("No members found!")
            return

        counts = {}

        for t in self.transactions:
            mid = t["member_id"]

            if mid not in counts:
                counts[mid] = 0

            counts[mid] += 1

        max_count = 0
        active_id = None

        for mid in counts:
            if counts[mid] > max_count:
                max_count = counts[mid]
                active_id = mid

        if active_id is None:
            print("No borrowing records!")
            return

        for member in self.members:
            if member["id"] == active_id:
                print("Most Active Member:", member["name"])
                print("Books Borrowed:", max_count)
                return

    # 3. Total overdue fines
    def total_fines(self):
        total = 0

        for t in self.transactions:
            total += t["fine"]

        print("Total Overdue Fines: Rs.", total)

    # 4. Average borrowing duration
    def average_duration(self):
        total = 0
        count = 0

        for t in self.transactions:
            if t["status"] == "Returned":
                total += t["duration"]
                count += 1

        if count == 0:
            print("No completed borrowing records!")
            return

        average = total / count

        print("Average Borrowing Duration:", average, "days")

    # 5. Category-wise borrowing statistics
    def category_statistics(self):
        categories = {}

        for t in self.transactions:

            for book in self.books:

                if book["id"] == t["book_id"]:

                    category = book["category"]

                    if category not in categories:
                        categories[category] = 0

                    categories[category] += 1

        print("\nCategory-wise Borrowing Statistics:")

        for category in categories:
            print(category, ":", categories[category])

    # 6. Books never borrowed
    def never_borrowed(self):
        print("\nBooks Never Borrowed:")

        found = False

        for book in self.books:
            if book["borrow_count"] == 0:
                print(book["title"])
                found = True

        if not found:
            print("All books have been borrowed!")
```

---

## Function-by-Function Explanation
1. **`top_books()` (Lines `267–275`):** Copies `self.books` so original order is untouched, sorts descending by `borrow_count` using `lambda`, and prints the top 3 (`temp[:3]`).
2. **`active_member()` (Lines `278–309`):** Counts borrowings per `member_id` in a `counts` dictionary, finds the highest count (`max_count`), and prints the matching member's name from `self.members`.
3. **`total_fines()` (Lines `312–318`):** Loops through all transactions and adds `t["fine"]` to `total`.
4. **`average_duration()` (Lines `321–336`):** Sums `duration` only for `"Returned"` transactions, checks `if count == 0:` to prevent `ZeroDivisionError`, and prints `total / count`.
5. **`category_statistics()` (Lines `339–358`):** Links each transaction's `book_id` to its book's `category` and counts borrows per category in a dictionary.
6. **`never_borrowed()` (Lines `361–372`):** Prints every book where `borrow_count == 0`, using a `found` flag if all books have been borrowed.

---

## Short Script (What to Say)
> "I handled **Part C: Library Analytics** (menu options 10–15). `top_books()` copies and sorts books by `borrow_count` descending to show the top 3. `active_member()` uses a dictionary to count transactions per member ID and finds the highest. `total_fines()` sums all fines across transactions. `average_duration()` averages the days for returned books while guarding against division by zero. `category_statistics()` counts borrowings per book category, and `never_borrowed()` lists books with `borrow_count == 0`."

---

## Likely Viva Questions
1. **Why use `self.books.copy()` before sorting?**  
   Because `.sort()` changes the list in place; copying preserves the original order of `self.books`.
2. **What does `lambda b: b["borrow_count"]` do?**  
   It tells `.sort()` which key inside each book dictionary to compare.
3. **Why filter `t["status"] == "Returned"` in `average_duration()`?**  
   Active loans have not been returned yet, so their `duration` is still `0`.
4. **What happens if `count == 0` isn't checked?**  
   Python raises a `ZeroDivisionError` when computing `total / count`.
