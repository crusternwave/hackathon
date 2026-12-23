"""
LibraryPro - Library Book & Borrowing Management System
Problem Statement 12 (Simplified & Easy-to-Explain Version)

Uses only Python standard library: csv, json, os, datetime
Works directly in Python IDLE (press F5 to run).
"""

import csv
import json
import os
from datetime import date, datetime, timedelta

# ---------------- CONFIGURATION ----------------
BOOKS_FILE = "books.csv"
MEMBERS_FILE = "members.csv"
BORROWINGS_FILE = "borrowings.json"
DATE_FMT = "%Y-%m-%d"
LOAN_DAYS = 14
FINE_PER_DAY = 5  # Rs. 5 per late day

# All records are kept in these 3 lists of dictionaries
books = []       # Loaded from books.csv
members = []     # Loaded from members.csv
borrowings = []  # Loaded from borrowings.json


# ---------------- HELPER FUNCTIONS ----------------
def find_book(book_id):
    for b in books:
        if b["book_id"].upper() == book_id.upper():
            return b
    return None


def find_member(member_id):
    for m in members:
        if m["member_id"].upper() == member_id.upper():
            return m
    return None


def get_date(prompt):
    """Reads a YYYY-MM-DD date; pressing Enter uses today's date."""
    while True:
        text = input(f"{prompt} (YYYY-MM-DD, Enter for today): ").strip()
        if text == "":
            return date.today()
        try:
            return datetime.strptime(text, DATE_FMT).date()
        except ValueError:
            print("Invalid date! Please use YYYY-MM-DD format.")


def print_book(b):
    print(
        f"{b['book_id']:<8} | {b['title']:<25} | {b['author']:<18} | "
        f"{b['category']:<14} | Rs.{b['price']:<8.2f} | Copies: {b['available_copies']}"
    )


# ---------------- D. DATA MANAGEMENT (CSV & JSON) ----------------
def save_books():
    fields = ["book_id", "title", "author", "category", "price", "available_copies"]
    with open(BOOKS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(books)


def save_members():
    fields = ["member_id", "name", "phone"]
    with open(MEMBERS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(members)


def save_borrowings():
    with open(BORROWINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(borrowings, f, indent=2)


def load_data():
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                row["price"] = float(row["price"])
                row["available_copies"] = int(row["available_copies"])
                books.append(row)

    if os.path.exists(MEMBERS_FILE):
        with open(MEMBERS_FILE, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                members.append(row)

    if os.path.exists(BORROWINGS_FILE):
        with open(BORROWINGS_FILE, "r", encoding="utf-8") as f:
            borrowings.extend(json.load(f))


# ---------------- A. BOOK INVENTORY MANAGEMENT ----------------
def add_book():
    book_id = input("Book ID: ").strip().upper()
    if not book_id or find_book(book_id):
        print("Book ID is empty or already exists.")
        return

    title = input("Title: ").strip()
    author = input("Author: ").strip()
    category = input("Category: ").strip()
    try:
        price = float(input("Price: "))
        copies = int(input("Available Copies: "))
        if price < 0 or copies < 0:
            raise ValueError
    except ValueError:
        print("Price and Copies must be valid non-negative numbers.")
        return

    books.append({
        "book_id": book_id,
        "title": title,
        "author": author,
        "category": category,
        "price": price,
        "available_copies": copies,
    })
    save_books()
    print("Book added successfully!")


def display_books():
    if not books:
        print("No books in inventory.")
        return
    print("\n--- ALL BOOKS ---")
    for b in books:
        print_book(b)


def search_books():
    key = input("Search by ID, Title, or Author: ").strip().lower()
    matches = [
        b for b in books
        if key in b["book_id"].lower()
        or key in b["title"].lower()
        or key in b["author"].lower()
    ]
    if not matches:
        print("No matching books found.")
        return
    for b in matches:
        print_book(b)


def update_book():
    book_id = input("Enter Book ID to update: ").strip()
    book = find_book(book_id)
    if not book:
        print("Book not found.")
        return

    print("Press Enter to keep the current value.")
    new_title = input(f"Title [{book['title']}]: ").strip()
    new_author = input(f"Author [{book['author']}]: ").strip()
    new_cat = input(f"Category [{book['category']}]: ").strip()
    new_price = input(f"Price [{book['price']}]: ").strip()
    new_copies = input(f"Available Copies [{book['available_copies']}]: ").strip()

    try:
        if new_price:
            price = float(new_price)
            if price < 0:
                raise ValueError
            book["price"] = price
        if new_copies:
            copies = int(new_copies)
            if copies < 0:
                raise ValueError
            book["available_copies"] = copies
    except ValueError:
        print("Invalid number entered. Update cancelled.")
        return

    if new_title:
        book["title"] = new_title
    if new_author:
        book["author"] = new_author
    if new_cat:
        book["category"] = new_cat

    save_books()
    print("Book updated successfully!")


def zero_copy_books():
    out = [b for b in books if b["available_copies"] == 0]
    if not out:
        print("All books have copies available.")
        return
    print("\n--- OUT-OF-STOCK BOOKS (0 COPIES) ---")
    for b in out:
        print_book(b)


def category_wise_books():
    if not books:
        print("No books in inventory.")
        return
    groups = {}
    for b in books:
        cat = b["category"]
        groups.setdefault(cat, []).append(b)

    for cat, items in groups.items():
        print(f"\nCategory: {cat} ({len(items)} book(s))")
        for b in items:
            print_book(b)


# ---------------- B. BORROWING MANAGEMENT ----------------
def register_member():
    member_id = input("Member ID: ").strip().upper()
    if not member_id or find_member(member_id):
        print("Member ID is empty or already exists.")
        return

    name = input("Member Name: ").strip()
    phone = input("Phone Number: ").strip()
    members.append({"member_id": member_id, "name": name, "phone": phone})
    save_members()
    print("Member registered successfully!")


def issue_book():
    member_id = input("Member ID: ").strip().upper()
    if not find_member(member_id):
        print("Member not registered.")
        return

    book_id = input("Book ID: ").strip().upper()
    book = find_book(book_id)
    if not book:
        print("Book not found.")
        return
    if book["available_copies"] <= 0:
        print("Sorry, no copies available.")
        return

    for t in borrowings:
        if (
            t["status"] == "Issued"
            and t["member_id"] == member_id
            and t["book_id"] == book_id
        ):
            print("This member already has this book issued.")
            return

    issue_dt = get_date("Issue Date")
    due_dt = issue_dt + timedelta(days=LOAN_DAYS)
    txn_id = f"T{len(borrowings) + 1}"

    borrowings.append({
        "txn_id": txn_id,
        "book_id": book_id,
        "member_id": member_id,
        "issue_date": issue_dt.strftime(DATE_FMT),
        "due_date": due_dt.strftime(DATE_FMT),
        "return_date": None,
        "status": "Issued",
        "overdue_days": 0,
        "fine": 0,
    })
    book["available_copies"] -= 1
    save_books()
    save_borrowings()
    print(f"Book issued! Txn ID: {txn_id} | Due Date: {due_dt}")


def return_book():
    active = [t for t in borrowings if t["status"] == "Issued"]
    if not active:
        print("No books are currently issued.")
        return

    print("\n--- CURRENTLY ISSUED BOOKS ---")
    for t in active:
        print(
            f"{t['txn_id']} | Book: {t['book_id']} | Member: {t['member_id']} | "
            f"Issued: {t['issue_date']} | Due: {t['due_date']}"
        )

    txn_id = input("Enter Txn ID to return: ").strip().upper()
    txn = next((t for t in active if t["txn_id"] == txn_id), None)
    if not txn:
        print("Active transaction not found.")
        return

    issue_dt = datetime.strptime(txn["issue_date"], DATE_FMT).date()
    due_dt = datetime.strptime(txn["due_date"], DATE_FMT).date()
    return_dt = get_date("Return Date")
    if return_dt < issue_dt:
        print("Return date cannot be before issue date.")
        return

    overdue_days = max(0, (return_dt - due_dt).days)
    fine = overdue_days * FINE_PER_DAY

    txn["return_date"] = return_dt.strftime(DATE_FMT)
    txn["status"] = "Returned"
    txn["overdue_days"] = overdue_days
    txn["fine"] = fine

    book = find_book(txn["book_id"])
    if book:
        book["available_copies"] += 1

    save_books()
    save_borrowings()
    print(f"Book returned! Overdue Days: {overdue_days} | Fine: Rs.{fine}")


# ---------------- C. LIBRARY ANALYTICS ----------------
def top_3_books():
    if not borrowings:
        print("No borrowing records yet.")
        return
    counts = {}
    for t in borrowings:
        bid = t["book_id"]
        counts[bid] = counts.get(bid, 0) + 1

    top = sorted(counts.items(), key=lambda item: item[1], reverse=True)[:3]
    print("\n--- TOP 3 MOST BORROWED BOOKS ---")
    for i, (bid, count) in enumerate(top, 1):
        b = find_book(bid)
        title = b["title"] if b else bid
        print(f"{i}. {title} ({bid}) - {count} time(s)")


def most_active_member():
    if not borrowings:
        print("No borrowing records yet.")
        return
    counts = {}
    for t in borrowings:
        mid = t["member_id"]
        counts[mid] = counts.get(mid, 0) + 1

    max_count = max(counts.values())
    print(f"\n--- MOST ACTIVE MEMBER(S) ({max_count} borrow(s)) ---")
    for mid, count in counts.items():
        if count == max_count:
            m = find_member(mid)
            name = m["name"] if m else mid
            print(f"- {name} ({mid})")


def total_overdue_fines():
    total = sum(t["fine"] for t in borrowings)
    print(f"Total Overdue Fines Collected: Rs.{total}")


def average_borrowing_duration():
    durations = []
    for t in borrowings:
        if t["status"] == "Returned":
            start = datetime.strptime(t["issue_date"], DATE_FMT).date()
            end = datetime.strptime(t["return_date"], DATE_FMT).date()
            durations.append((end - start).days)

    if not durations:
        print("No returned books yet.")
        return
    avg = sum(durations) / len(durations)
    print(f"Average Borrowing Duration: {avg:.2f} day(s)")


def category_borrow_stats():
    if not borrowings:
        print("No borrowing records yet.")
        return
    stats = {}
    for t in borrowings:
        b = find_book(t["book_id"])
        cat = b["category"] if b else "Unknown"
        stats[cat] = stats.get(cat, 0) + 1

    print("\n--- CATEGORY-WISE BORROWING STATS ---")
    for cat, count in stats.items():
        print(f"{cat}: {count} borrow(s)")


def never_borrowed_books():
    borrowed_ids = {t["book_id"] for t in borrowings}
    unused = [b for b in books if b["book_id"] not in borrowed_ids]
    if not unused:
        print("Every book has been borrowed at least once.")
        return
    print("\n--- BOOKS NEVER BORROWED ---")
    for b in unused:
        print_book(b)


# ---------------- D. MONTHLY ACTIVITY REPORT ----------------
def generate_monthly_report():
    default_month = date.today().strftime("%Y-%m")
    month = input(f"Enter month (YYYY-MM) [default {default_month}]: ").strip()
    if not month:
        month = default_month
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month format! Use YYYY-MM.")
        return

    issued = [t for t in borrowings if t["issue_date"].startswith(month)]
    returned = [
        t for t in borrowings
        if t["return_date"] and t["return_date"].startswith(month)
    ]
    overdue = [t for t in returned if t["overdue_days"] > 0]
    fines = sum(t["fine"] for t in returned)

    lines = [
        f"=== LIBRARY ACTIVITY REPORT ({month}) ===",
        f"Total Book Titles      : {len(books)}",
        f"Total Members          : {len(members)}",
        f"Books Issued in Month  : {len(issued)}",
        f"Books Returned in Month: {len(returned)}",
        f"Overdue Returns        : {len(overdue)}",
        f"Fines Collected        : Rs.{fines}",
    ]
    report = "\n".join(lines)
    print("\n" + report)

    filename = f"report_{month}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"Report saved to {filename}")


# ---------------- MAIN MENU ----------------
def main():
    load_data()
    print(f"Loaded {len(books)} book(s), {len(members)} member(s), {len(borrowings)} borrowing(s).")

    while True:
        print("\n========== LIBRARYPRO MENU ==========")
        print("A. Book Inventory")
        print("  1. Add Book              2. Display All Books")
        print("  3. Search Book           4. Update Book")
        print("  5. Zero-Copy Books       6. Category-wise Books")
        print("B. Borrowing Management")
        print("  7. Register Member       8. Issue Book")
        print("  9. Return Book (with Fine)")
        print("C. Library Analytics")
        print(" 10. Top 3 Borrowed Books 11. Most Active Member")
        print(" 12. Total Overdue Fines  13. Avg Borrow Duration")
        print(" 14. Category Borrow Stats 15. Never Borrowed Books")
        print("D. Reports & Exit")
        print(" 16. Monthly Activity Report")
        print("  0. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1": add_book()
        elif choice == "2": display_books()
        elif choice == "3": search_books()
        elif choice == "4": update_book()
        elif choice == "5": zero_copy_books()
        elif choice == "6": category_wise_books()
        elif choice == "7": register_member()
        elif choice == "8": issue_book()
        elif choice == "9": return_book()
        elif choice == "10": top_3_books()
        elif choice == "11": most_active_member()
        elif choice == "12": total_overdue_fines()
        elif choice == "13": average_borrowing_duration()
        elif choice == "14": category_borrow_stats()
        elif choice == "15": never_borrowed_books()
        elif choice == "16": generate_monthly_report()
        elif choice == "0":
            save_books()
            save_members()
            save_borrowings()
            print("Data saved to CSV and JSON. Goodbye!")
            break
        else:
            print("Invalid choice! Enter 0 to 16.")


if __name__ == "__main__":
    main()
