# Part A Guide (Person 1) — Book Inventory Management

**Covers:** Lines `18–128` of [code.py](../code.py) (Menu options **1–6**)  
**Goal:** Add, display, search, update, and organize all books in the library.

---

## What Data Structure You Manage
Each book is a **dictionary** stored inside the list `self.books`:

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

> `borrow_count` starts at `0` so **Part C (Person 3)** can track top borrowed and never-borrowed books.

---

## Your Exact Code (`code.py`, Lines `18–128`)

```python
    # ==================================
    # PART A (PERSON 1): BOOK INVENTORY MANAGEMENT
    # ==================================

    # 1. Add books
    def add_book(self):
        bid = int(input("Enter Book ID: "))

        for book in self.books:
            if book["id"] == bid:
                print("Book ID already exists!")
                return

        title = input("Enter Title: ")
        author = input("Enter Author: ")
        category = input("Enter Category: ")
        price = float(input("Enter Price: "))
        copies = int(input("Enter Available Copies: "))

        book = {
            "id": bid,
            "title": title,
            "author": author,
            "category": category,
            "price": price,
            "copies": copies,
            "borrow_count": 0
        }

        self.books.append(book)
        self.save_books()

        print("Book added successfully!")

    # 2. Display all books
    def display_books(self):
        if len(self.books) == 0:
            print("No books available!")
            return

        for book in self.books:
            print("\nBook ID:", book["id"])
            print("Title:", book["title"])
            print("Author:", book["author"])
            print("Category:", book["category"])
            print("Price:", book["price"])
            print("Available Copies:", book["copies"])

    # 3. Search books
    def search_book(self):
        key = input("Enter Book ID, Title or Author: ")

        for book in self.books:
            if (key.lower() == str(book["id"]).lower()
                or key.lower() == book["title"].lower()
                or key.lower() == book["author"].lower()):

                print("\nBook Found!")
                print(book)
                return

        print("Book not found!")

    # 4. Update book details
    def update_book(self):
        bid = int(input("Enter Book ID: "))

        for book in self.books:
            if book["id"] == bid:

                book["title"] = input("Enter New Title: ")
                book["author"] = input("Enter New Author: ")
                book["category"] = input("Enter New Category: ")
                book["price"] = float(input("Enter New Price: "))
                book["copies"] = int(input("Enter New Copies: "))

                self.save_books()

                print("Book updated successfully!")
                return

        print("Book not found!")

    # 5. Books with zero copies
    def unavailable_books(self):
        found = False

        for book in self.books:
            if book["copies"] == 0:
                print(book["title"])
                found = True

        if not found:
            print("All books are available!")

    # 6. Category-wise books
    def category_books(self):
        categories = []

        for book in self.books:
            category = book["category"]

            if category not in categories:
                categories.append(category)

        for category in categories:
            print("\nCategory:", category)

            for book in self.books:
                if book["category"] == category:
                    print(book["title"])
```

---

## Function-by-Function Explanation
1. **`add_book()` (Lines `23–50`):** Reads Book ID (`int`), checks `self.books` to prevent duplicates, collects Title, Author, Category, Price (`float`), and Copies (`int`), sets `borrow_count` to `0`, appends to `self.books`, and saves to `books.csv`.
2. **`display_books()` (Lines `53–64`):** Checks if `self.books` is empty; otherwise prints each book's details.
3. **`search_book()` (Lines `67–79`):** Matches `key.lower()` against ID, Title, or Author (case-insensitive) and prints the found book.
4. **`update_book()` (Lines `82–99`):** Finds a book by ID, replaces its fields with the new input values, and calls `self.save_books()`.
5. **`unavailable_books()` (Lines `102–111`):** Uses a `found = False` flag and prints every book with `copies == 0`.
6. **`category_books()` (Lines `114–128`):** First builds a unique `categories` list, then prints all book titles grouped under each category.

---

## Short Script (What to Say)
> "I handled **Part A: Book Inventory Management** (menu options 1–6). Each book is stored as a dictionary inside `self.books`. Users can add books with duplicate ID protection, view all books, search case-insensitively by ID, title, or author, update existing details, check books with zero available copies, and list books grouped by category. Whenever a book is added or updated, we call `self.save_books()` so `books.csv` stays updated."

---

## Likely Viva Questions
1. **Why use `return` after finding a duplicate Book ID?**  
   To immediately exit `add_book()` so the duplicate entry is not added.
2. **Why use `.lower()` in `search_book()`?**  
   To make searches case-insensitive (`"python"` matches `"Python"`).
3. **Why is `borrow_count` set to `0` when adding a book?**  
   A new book has not been borrowed yet, and Part C uses `borrow_count` for analytics.
4. **How does `category_books()` avoid repeating category headings?**  
   It first collects unique category names using `if category not in categories:`.
