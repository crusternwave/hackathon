# Part A Guide — Book Inventory Management (`code.py`)

**Covers:** Lines `69–181` of [code.py](code.py) (Menu options **1–6**)  
**Goal:** Store, view, search, update, and organize all books in the library.

---

## What Data Structure Is Used?
Each book is stored as a **dictionary** inside the list `self.books`:

```python
{
    "id": 101,
    "title": "Python Basics",
    "author": "John Doe",
    "category": "Programming",
    "price": 500.0,
    "copies": 4,
    "borrow_count": 0
}
```

> `borrow_count` starts at `0` so Part C can easily track the most borrowed and never-borrowed books.

---

## Function-by-Function Explanation

### 1. `add_book()` — Lines `73–101`
- Asks for Book ID (`int`).
- Loops through `self.books` to check if that ID already exists. If it does, prints `"Book ID already exists!"` and returns early.
- Reads Title, Author, Category, Price (`float`), and Available Copies (`int`).
- Creates a book dictionary with `"borrow_count": 0`, appends it to `self.books`, and calls `self.save_books()` to write `books.csv`.

### 2. `display_books()` — Lines `103–115`
- First checks `if len(self.books) == 0:` and prints `"No books available!"`.
- Otherwise, loops through every book in `self.books` and prints ID, Title, Author, Category, Price, and Available Copies.

### 3. `search_book()` — Lines `117–131`
- Takes one input (`key`) — can be Book ID, Title, or Author.
- Compares `key.lower()` with `str(book["id"]).lower()`, `book["title"].lower()`, and `book["author"].lower()` so the search is **case-insensitive**.
- Prints the matching book dictionary and returns, or prints `"Book not found!"` if none match.

### 4. `update_book()` — Lines `133–151`
- Asks for the Book ID to update.
- Searches `self.books`; when found, overwrites `title`, `author`, `category`, `price`, and `copies` directly inside that dictionary.
- Calls `self.save_books()` so changes are saved to `books.csv`.

### 5. `unavailable_books()` — Lines `153–163`
- Uses a `found = False` flag.
- Loops through `self.books` and prints the title of every book where `book["copies"] == 0`.
- If `found` is still `False` after the loop, prints `"All books are available!"`.

### 6. `category_books()` — Lines `165–181`
- First loop collects all **unique** category names into a `categories` list (`if category not in categories:`).
- Second loop prints each category heading and then every book belonging to that category.

---

## Key Python Concepts Used
- Lists and dictionaries (`self.books`)
- `for` loops and `if` conditions
- Duplicate check with early `return`
- Case-insensitive comparison using `.lower()`
- Boolean flag pattern (`found = False`)

---

## Short Script (What to Say)
> "Part A manages the library's book inventory inside `self.books`, which is a list of dictionaries. Users can add books with duplicate ID checks, display all books, search case-insensitively by ID, title, or author, update existing book details, list out-of-stock books with zero copies, and view books grouped by category. Every change calls `self.save_books()` to keep `books.csv` updated."

---

## Likely Viva Questions
1. **Why do we use `return` after finding a duplicate Book ID?**  
   To immediately stop `add_book()` so the duplicate book is not added.
2. **Why convert both sides to `.lower()` in `search_book()`?**  
   So searching `"python"` matches `"Python"` regardless of uppercase/lowercase typing.
3. **Why is `borrow_count` initialized to `0` when adding a book?**  
   Because a newly added book has never been borrowed yet, and Part C uses this count for top books and never-borrowed analytics.
4. **How does `category_books()` avoid printing the same category twice?**  
   It builds a `categories` list first and only appends a category if it is not already in that list.
