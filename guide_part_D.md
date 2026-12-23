# Part D Guide — Reports & Data Management (`code.py`)

**Covers:** Lines `10–67`, `424–449`, and `452–540` of [code.py](code.py)  
**Goal:** Permanently store records in CSV & JSON files, reload them automatically on startup, generate monthly reports, and run the menu loop.

---

## Files Used by `code.py`

| Data | File | Format | Functions |
|------|------|--------|-----------|
| Books | `books.csv` | CSV | `save_books()` / `load_books()` |
| Members | `members.json` | JSON | `save_members()` / `load_members()` |
| Borrowing Transactions | `transactions.json` | JSON | `save_transactions()` / `load_transactions()` |

> **Important Note Before Running:** Your folder currently has an older `books.csv` with headers `book_id,title,author,category,price,available_copies`, whereas `code.py` expects integer `id` and columns `id,title,author,category,price,copies,borrow_count`. Rename or replace that old `books.csv` before running `code.py`, otherwise `load_books()` will raise `KeyError: 'id'`.

---

## Function-by-Function Explanation

### 1. `__init__()` — Lines `10–17`
- Creates three empty lists: `self.books`, `self.members`, and `self.transactions`.
- Immediately calls `load_books()`, `load_members()`, and `load_transactions()` so previously saved data is restored automatically when the program starts.

### 2. `save_books()` & `load_books()` — Lines `23–45`
- **`save_books()`:** Opens `books.csv` with `newline=""`, creates a `csv.DictWriter` with exact column names (`fields`), writes the header row (`writeheader()`), and writes all book dictionaries (`writerows()`).
- **`load_books()`:** Checks `os.path.exists("books.csv")` first so the program doesn't crash on the first run. Reads rows using `csv.DictReader`, and converts strings back into proper numbers (`int` for `id`, `copies`, `borrow_count`; `float` for `price`).

### 3. `save_members()` & `load_members()` — Lines `47–56`
- Uses `json.dump(self.members, file, indent=4)` to save cleanly formatted JSON to `members.json`.
- Uses `os.path.exists("members.json")` and `json.load(file)` to reload the list on startup.

### 4. `save_transactions()` & `load_transactions()` — Lines `58–67`
- Uses `json.dump(..., indent=4)` to save `self.transactions` to `transactions.json`.
- Uses `os.path.exists("transactions.json")` and `json.load(file)` to reload transactions on startup.

### 5. `monthly_report()` — Lines `428–449`
- Asks for a month in `YYYY-MM` format (e.g., `2026-12`).
- Loops through `self.transactions`:
  - Counts `issued` if `t["issue_date"].startswith(month)`.
  - Counts `returned` and adds `t["fine"]` if `t["return_date"] is not None` and `t["return_date"].startswith(month)`.
- Prints the formatted summary (Month, Books Issued, Books Returned, Fines Collected).

### 6. `menu()` & Program Startup — Lines `455–540`
- Runs an infinite `while True:` loop displaying options `1–17`.
- Uses `if / elif / else` to call the matching method on `self`.
- Option `17` prints a goodbye message and breaks out of the loop.
- At the bottom (`lines 539–540`), `library = Library()` loads all files and `library.menu()` starts the program.

---

## Key Python Concepts Used
- `csv.DictWriter` and `csv.DictReader` for CSV files
- `json.dump(..., indent=4)` and `json.load()` for JSON files
- `os.path.exists()` to safely handle first-time runs
- Type conversion when loading CSV (`int()`, `float()`)
- String prefix matching with `.startswith(month)`
- Object-Oriented Programming (`class Library`, `self`, `__init__`)

---

## Short Script (What to Say)
> "Part D handles data persistence, reporting, and the main menu. When `Library()` is created, `__init__` automatically loads existing records from `books.csv`, `members.json`, and `transactions.json`, using `os.path.exists()` so it works safely on the first run. Books are saved as CSV using `DictWriter` and converted back to integers and floats on load, while members and transactions are stored as indented JSON using `json.dump()` and `json.load()`. The `monthly_report()` method filters transactions by the `YYYY-MM` prefix to show books issued, books returned, and total fines collected for that month."

---

## Likely Viva Questions
1. **Why do we convert `row["price"]` and `row["copies"]` after `csv.DictReader`?**  
   CSV files store everything as text strings; without conversion, comparisons and math like `copies -= 1` would fail.
2. **Why is `newline=""` passed when opening `books.csv` for writing?**  
   On Windows, it prevents the `csv` module from inserting extra blank lines between rows.
3. **Why check `os.path.exists()` before loading files?**  
   If the program runs for the first time before any data is saved, opening a missing file would throw a `FileNotFoundError`.
4. **Why check `t["return_date"] is not None` before `.startswith(month)`?**  
   Unreturned books have `return_date` set to `None`, and calling `.startswith()` on `None` would raise an `AttributeError`.
