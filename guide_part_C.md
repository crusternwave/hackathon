# Part C Guide — Library Analytics (`code.py`)

**Covers:** Lines `316–422` of [code.py](code.py) (Menu options **10–15**)  
**Goal:** Turn raw books, members, and transaction records into useful summary insights.

---

## Function-by-Function Explanation

### 1. `top_books()` — Lines `320–329`
- Makes a copy of `self.books` (`temp = self.books.copy()`) so the original list order is **not** changed.
- Sorts `temp` in descending order by `borrow_count`:
  ```python
  temp.sort(key=lambda b: b["borrow_count"], reverse=True)
  ```
- Slices the first 3 items (`temp[:3]`) and prints each title and borrow count.

### 2. `active_member()` — Lines `331–362`
- Checks if `self.members` is empty.
- Builds a dictionary `counts` mapping each `member_id` to how many times they appear in `self.transactions`.
- Loops through `counts` to track the highest count (`max_count`) and the matching member ID (`active_id`).
- If `active_id` is `None` (no transactions), prints `"No borrowing records!"`.
- Otherwise, looks up the member's name in `self.members` and prints the name and borrow count.

### 3. `total_fines()` — Lines `364–371`
- Initializes `total = 0`.
- Loops through every transaction in `self.transactions` and adds `t["fine"]` to `total`.
- Prints the total overdue fines collected.

### 4. `average_duration()` — Lines `373–389`
- Initializes `total = 0` and `count = 0`.
- Loops through `self.transactions`, and **only for returned books** (`t["status"] == "Returned"`), adds `t["duration"]` to `total` and increments `count`.
- Checks `if count == 0:` to prevent a **ZeroDivisionError**.
- Calculates `average = total / count` and prints it in days.

### 5. `category_statistics()` — Lines `391–409`
- Creates an empty dictionary `categories = {}`.
- For each transaction in `self.transactions`, finds the matching book in `self.books` (`book["id"] == t["book_id"]`), gets its `category`, and increments `categories[category]`.
- Prints each category and its total number of borrowings.

### 6. `never_borrowed()` — Lines `411–422`
- Uses a `found = False` flag.
- Loops through `self.books` and prints the title of every book where `book["borrow_count"] == 0`.
- If none match, prints `"All books have been borrowed!"`.

---

## Key Python Concepts Used
- List copying (`.copy()`) to avoid modifying original order
- Custom sorting with `.sort(key=lambda ..., reverse=True)` and slicing (`[:3]`)
- Frequency counting with a dictionary (`counts = {}`)
- Guarding against division by zero (`if count == 0:`)
- Accumulator pattern (`total += ...`)

---

## Short Script (What to Say)
> "Part C computes six analytics from our stored records. `top_books()` copies and sorts books by `borrow_count` descending to show the top 3. `active_member()` counts transactions per member ID using a dictionary and finds the maximum. `total_fines()` sums all recorded fines. `average_duration()` averages the duration of returned books while guarding against division by zero. `category_statistics()` matches each transaction to its book's category to count borrows per category. Finally, `never_borrowed()` lists books whose `borrow_count` is still zero."

---

## Likely Viva Questions
1. **Why use `self.books.copy()` before calling `.sort()`?**  
   Because `.sort()` modifies the list in place; copying keeps `self.books` in its original order.
2. **What does `lambda b: b["borrow_count"]` do?**  
   It is a short one-line function that tells `.sort()` which field inside each book dictionary to sort by.
3. **Why does `average_duration()` only check transactions with `status == "Returned"`?**  
   Because currently issued books haven't been returned yet, so their `duration` is still `0`.
4. **What error would happen if `count == 0` was not checked?**  
   `ZeroDivisionError` when computing `total / count`.
