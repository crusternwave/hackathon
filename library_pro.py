"""
LibraryPro - Library Book & Borrowing Management System
Course: UE26CS151A - Python for Computational Problem Solving
Problem Statement 12 (Hackathon Level 3)

A menu-driven, Python IDLE-friendly application using only the Python
standard library with persistent CSV and JSON storage.
"""

from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
import json
import os

# ---------------------------------------------------------------------------
# Configuration Constants
# ---------------------------------------------------------------------------
BASE_DIR = (
    os.path.dirname(os.path.abspath(__file__))
    if "__file__" in globals()
    else os.getcwd()
)
BOOKS_FILE = os.path.join(BASE_DIR, "books.csv")
MEMBERS_FILE = os.path.join(BASE_DIR, "members.csv")
BORROWINGS_FILE = os.path.join(BASE_DIR, "borrowings.json")

DATE_FORMAT = "%Y-%m-%d"
DEFAULT_LOAN_DAYS = 14
FINE_PER_DAY = 5.0  # Currency units (e.g., INR) per overdue day

BOOK_FIELDS = [
    "book_id",
    "title",
    "author",
    "category",
    "price",
    "available_copies",
]
MEMBER_FIELDS = [
    "member_id",
    "name",
    "contact",
    "email",
    "join_date",
]


# ---------------------------------------------------------------------------
# General Helpers & Input Validation
# ---------------------------------------------------------------------------
def print_header(title):
    line = "=" * 68
    print(f"\n{line}")
    print(title.center(68))
    print(line)


def print_subheader(title):
    print(f"\n--- {title} ---")


def truncate(text, width):
    text = str(text)
    if len(text) <= width:
        return text
    return text[: max(0, width - 3)] + "..."


def parse_date(date_str):
    return datetime.strptime(date_str, DATE_FORMAT).date()


def input_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  [Error] Input cannot be empty. Please try again.")


def input_float(prompt, min_val=0.0):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < min_val:
                print(f"  [Error] Value must be at least {min_val}.")
                continue
            return round(value, 2)
        except ValueError:
            print("  [Error] Please enter a valid number.")


def input_int(prompt, min_val=0):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value < min_val:
                print(f"  [Error] Value must be an integer >= {min_val}.")
                continue
            return value
        except ValueError:
            print("  [Error] Please enter a valid whole number.")


def input_optional_float(prompt, current_value, min_val=0.0):
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return current_value
        try:
            value = float(raw)
            if value < min_val:
                print(f"  [Error] Value must be at least {min_val}.")
                continue
            return round(value, 2)
        except ValueError:
            print("  [Error] Please enter a valid number or press Enter to keep current.")


def input_optional_int(prompt, current_value, min_val=0):
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return current_value
        try:
            value = int(raw)
            if value < min_val:
                print(f"  [Error] Value must be an integer >= {min_val}.")
                continue
            return value
        except ValueError:
            print("  [Error] Please enter a valid whole number or press Enter to keep current.")


def input_date(prompt, default_date=None, min_date=None):
    default_str = default_date.strftime(DATE_FORMAT) if default_date else ""
    hint = f" [default {default_str}]" if default_str else ""
    while True:
        raw = input(f"{prompt} (YYYY-MM-DD){hint}: ").strip()
        if raw == "" and default_date is not None:
            parsed = default_date
        else:
            try:
                parsed = parse_date(raw)
            except ValueError:
                print("  [Error] Invalid date format. Use YYYY-MM-DD (e.g., 2026-12-23).")
                continue
        if min_date is not None and parsed < min_date:
            print(f"  [Error] Date cannot be earlier than {min_date.strftime(DATE_FORMAT)}.")
            continue
        return parsed


def input_month(prompt, default_month):
    while True:
        raw = input(f"{prompt} (YYYY-MM) [default {default_month}]: ").strip()
        if raw == "":
            return default_month
        try:
            datetime.strptime(raw, "%Y-%m")
            return raw
        except ValueError:
            print("  [Error] Invalid month format. Use YYYY-MM (e.g., 2026-12).")


def next_txn_id(borrowings):
    max_num = 0
    for txn in borrowings:
        tid = txn.get("txn_id", "")
        if tid.startswith("TXN") and tid[3:].isdigit():
            max_num = max(max_num, int(tid[3:]))
    return f"TXN{max_num + 1:04d}"


def find_book_index(books, book_id):
    target = book_id.strip().upper()
    for i, book in enumerate(books):
        if book["book_id"].upper() == target:
            return i
    return -1


def find_member(members, member_id):
    target = member_id.strip().upper()
    for member in members:
        if member["member_id"].upper() == target:
            return member
    return None


def get_book_map(books):
    return {book["book_id"]: book for book in books}


def get_member_map(members):
    return {member["member_id"]: member for member in members}


def print_books_table(books):
    if not books:
        print("  No books found.")
        return
    header = (
        f"{'ID':<8} {'Title':<28} {'Author':<20} "
        f"{'Category':<15} {'Price':>9} {'Copies':>7}"
    )
    print(header)
    print("-" * len(header))
    for book in books:
        print(
            f"{book['book_id']:<8} "
            f"{truncate(book['title'], 27):<28} "
            f"{truncate(book['author'], 19):<20} "
            f"{truncate(book['category'], 14):<15} "
            f"{book['price']:>9.2f} "
            f"{book['available_copies']:>7}"
        )


def print_members_table(members):
    if not members:
        print("  No members registered.")
        return
    header = f"{'ID':<8} {'Name':<24} {'Contact':<15} {'Email':<26} {'Joined':<12}"
    print(header)
    print("-" * len(header))
    for member in members:
        print(
            f"{member['member_id']:<8} "
            f"{truncate(member['name'], 23):<24} "
            f"{truncate(member['contact'], 14):<15} "
            f"{truncate(member['email'], 25):<26} "
            f"{member['join_date']:<12}"
        )


def print_borrowings_table(records, book_map, member_map):
    if not records:
        print("  No borrowing transactions found.")
        return
    header = (
        f"{'Txn ID':<9} {'Book':<22} {'Member':<18} "
        f"{'Issued':<11} {'Due':<11} {'Returned':<11} {'Status':<10} {'Fine':>7}"
    )
    print(header)
    print("-" * len(header))
    for txn in records:
        book_label = (
            book_map[txn["book_id"]]["title"]
            if txn["book_id"] in book_map
            else txn["book_id"]
        )
        member_label = (
            member_map[txn["member_id"]]["name"]
            if txn["member_id"] in member_map
            else txn["member_id"]
        )
        ret_str = txn["return_date"] if txn["return_date"] else "-"
        print(
            f"{txn['txn_id']:<9} "
            f"{truncate(book_label, 21):<22} "
            f"{truncate(member_label, 17):<18} "
            f"{txn['issue_date']:<11} "
            f"{txn['due_date']:<11} "
            f"{ret_str:<11} "
            f"{txn['status']:<10} "
            f"{txn['fine']:>7.2f}"
        )


# ---------------------------------------------------------------------------
# D. Data Persistence (CSV & JSON)
# ---------------------------------------------------------------------------
def load_books():
    books = []
    if not os.path.exists(BOOKS_FILE):
        return books
    try:
        with open(BOOKS_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get("book_id"):
                    continue
                books.append(
                    {
                        "book_id": row["book_id"].strip().upper(),
                        "title": row["title"].strip(),
                        "author": row["author"].strip(),
                        "category": row["category"].strip(),
                        "price": round(float(row["price"]), 2),
                        "available_copies": int(row["available_copies"]),
                    }
                )
    except (OSError, ValueError, KeyError) as exc:
        print(f"  [Warning] Could not load {BOOKS_FILE}: {exc}")
    return books


def save_books(books):
    try:
        with open(BOOKS_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=BOOK_FIELDS)
            writer.writeheader()
            for book in books:
                writer.writerow(book)
    except OSError as exc:
        print(f"  [Error] Failed to save books: {exc}")


def load_members():
    members = []
    if not os.path.exists(MEMBERS_FILE):
        return members
    try:
        with open(MEMBERS_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get("member_id"):
                    continue
                members.append(
                    {
                        "member_id": row["member_id"].strip().upper(),
                        "name": row["name"].strip(),
                        "contact": row["contact"].strip(),
                        "email": row.get("email", "").strip(),
                        "join_date": row.get("join_date", "").strip(),
                    }
                )
    except (OSError, KeyError) as exc:
        print(f"  [Warning] Could not load {MEMBERS_FILE}: {exc}")
    return members


def save_members(members):
    try:
        with open(MEMBERS_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=MEMBER_FIELDS)
            writer.writeheader()
            for member in members:
                writer.writerow(member)
    except OSError as exc:
        print(f"  [Error] Failed to save members: {exc}")


def load_borrowings():
    if not os.path.exists(BORROWINGS_FILE):
        return []
    try:
        with open(BORROWINGS_FILE, mode="r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            print(f"  [Warning] Unexpected format in {BORROWINGS_FILE}; starting empty.")
    except (OSError, json.JSONDecodeError) as exc:
        print(f"  [Warning] Could not load {BORROWINGS_FILE}: {exc}")
    return []


def save_borrowings(borrowings):
    try:
        with open(BORROWINGS_FILE, mode="w", encoding="utf-8") as f:
            json.dump(borrowings, f, indent=2)
    except OSError as exc:
        print(f"  [Error] Failed to save borrowings: {exc}")


def save_all(books, members, borrowings, quiet=False):
    save_books(books)
    save_members(members)
    save_borrowings(borrowings)
    if not quiet:
        print("  [Saved] books.csv, members.csv, and borrowings.json updated.")


# ---------------------------------------------------------------------------
# A. Book Inventory Management
# ---------------------------------------------------------------------------
def add_book(books):
    print_subheader("Add New Book")
    book_id = input_non_empty("Enter Book ID (e.g., B101): ").upper()
    if find_book_index(books, book_id) != -1:
        print(f"  [Error] Book ID '{book_id}' already exists.")
        return

    title = input_non_empty("Enter Title: ")
    author = input_non_empty("Enter Author: ")
    category = input_non_empty("Enter Category (e.g., Fiction, Science, CS): ")
    price = input_float("Enter Price: ", min_val=0.0)
    copies = input_int("Enter Available Copies: ", min_val=0)

    books.append(
        {
            "book_id": book_id,
            "title": title,
            "author": author,
            "category": category,
            "price": price,
            "available_copies": copies,
        }
    )
    save_books(books)
    print(f"  [Success] Book '{title}' ({book_id}) added to inventory.")


def display_all_books(books):
    print_subheader(f"All Books ({len(books)} titles)")
    print_books_table(books)


def search_books(books):
    print_subheader("Search Books")
    query = input_non_empty("Enter Book ID, Title, or Author keyword: ").lower()
    matches = [
        book
        for book in books
        if query in book["book_id"].lower()
        or query in book["title"].lower()
        or query in book["author"].lower()
    ]
    print(f"\nFound {len(matches)} matching book(s):")
    print_books_table(matches)


def update_book(books):
    print_subheader("Update Book Details")
    book_id = input_non_empty("Enter Book ID to update: ").upper()
    idx = find_book_index(books, book_id)
    if idx == -1:
        print(f"  [Error] Book ID '{book_id}' not found.")
        return

    book = books[idx]
    print("  Press Enter to keep the current value shown in brackets.")
    new_title = input(f"Title [{book['title']}]: ").strip()
    new_author = input(f"Author [{book['author']}]: ").strip()
    new_category = input(f"Category [{book['category']}]: ").strip()
    new_price = input_optional_float(f"Price [{book['price']:.2f}]: ", book["price"], 0.0)
    new_copies = input_optional_int(
        f"Available Copies [{book['available_copies']}]: ",
        book["available_copies"],
        0,
    )

    if new_title:
        book["title"] = new_title
    if new_author:
        book["author"] = new_author
    if new_category:
        book["category"] = new_category
    book["price"] = new_price
    book["available_copies"] = new_copies

    save_books(books)
    print(f"  [Success] Book '{book['book_id']}' updated.")


def show_zero_copy_books(books):
    print_subheader("Books with Zero Available Copies (Out of Stock)")
    out_of_stock = [book for book in books if book["available_copies"] == 0]
    print(f"Total out-of-stock titles: {len(out_of_stock)}")
    print_books_table(out_of_stock)


def display_category_wise_books(books):
    print_subheader("Category-wise Book Collections")
    if not books:
        print("  No books in inventory.")
        return

    grouped = defaultdict(list)
    for book in books:
        grouped[book["category"]].append(book)

    for category in sorted(grouped.keys(), key=str.lower):
        cat_books = grouped[category]
        total_copies = sum(b["available_copies"] for b in cat_books)
        print(
            f"\nCategory: {category} "
            f"({len(cat_books)} title(s), {total_copies} available copies)"
        )
        print_books_table(cat_books)


# ---------------------------------------------------------------------------
# B. Borrowing Management
# ---------------------------------------------------------------------------
def register_member(members):
    print_subheader("Register Library Member")
    member_id = input_non_empty("Enter Member ID (e.g., M001): ").upper()
    if find_member(members, member_id) is not None:
        print(f"  [Error] Member ID '{member_id}' is already registered.")
        return

    name = input_non_empty("Enter Member Name: ")
    contact = input_non_empty("Enter Contact Number: ")
    email = input("Enter Email (optional): ").strip() or "N/A"
    join_date = input_date("Enter Join Date", default_date=date.today())

    members.append(
        {
            "member_id": member_id,
            "name": name,
            "contact": contact,
            "email": email,
            "join_date": join_date.strftime(DATE_FORMAT),
        }
    )
    save_members(members)
    print(f"  [Success] Member '{name}' ({member_id}) registered.")


def display_all_members(members):
    print_subheader(f"Registered Library Members ({len(members)})")
    print_members_table(members)


def issue_book(books, members, borrowings):
    print_subheader("Issue a Book")
    if not books:
        print("  [Error] No books in inventory.")
        return
    if not members:
        print("  [Error] No registered members. Please register a member first.")
        return

    member_id = input_non_empty("Enter Member ID: ").upper()
    member = find_member(members, member_id)
    if member is None:
        print(f"  [Error] Member ID '{member_id}' is not registered.")
        return

    book_id = input_non_empty("Enter Book ID: ").upper()
    idx = find_book_index(books, book_id)
    if idx == -1:
        print(f"  [Error] Book ID '{book_id}' not found.")
        return

    book = books[idx]
    if book["available_copies"] <= 0:
        print(
            f"  [Unavailable] '{book['title']}' ({book['book_id']}) "
            "has 0 available copies."
        )
        return

    # Prevent duplicate active borrowing of the same book by the same member
    for txn in borrowings:
        if (
            txn["status"] == "Issued"
            and txn["member_id"] == member["member_id"]
            and txn["book_id"] == book["book_id"]
        ):
            print(
                f"  [Error] {member['name']} already has an active copy of "
                f"'{book['title']}' (Txn {txn['txn_id']})."
            )
            return

    issue_dt = input_date("Enter Issue Date", default_date=date.today())
    default_due = issue_dt + timedelta(days=DEFAULT_LOAN_DAYS)
    due_dt = input_date(
        f"Enter Due / Expected Return Date (default +{DEFAULT_LOAN_DAYS} days)",
        default_date=default_due,
        min_date=issue_dt,
    )

    txn_id = next_txn_id(borrowings)
    txn = {
        "txn_id": txn_id,
        "book_id": book["book_id"],
        "member_id": member["member_id"],
        "issue_date": issue_dt.strftime(DATE_FORMAT),
        "due_date": due_dt.strftime(DATE_FORMAT),
        "return_date": None,
        "status": "Issued",
        "overdue_days": 0,
        "fine": 0.0,
    }
    borrowings.append(txn)
    book["available_copies"] -= 1

    save_books(books)
    save_borrowings(borrowings)

    print(f"\n  [Success] Book issued successfully!")
    print(f"  Transaction ID : {txn_id}")
    print(f"  Book           : {book['title']} ({book['book_id']})")
    print(f"  Member         : {member['name']} ({member['member_id']})")
    print(f"  Issue Date     : {txn['issue_date']}")
    print(f"  Due Date       : {txn['due_date']}")
    print(f"  Copies Left    : {book['available_copies']}")


def return_book(books, members, borrowings):
    print_subheader("Process Book Return")
    active = [txn for txn in borrowings if txn["status"] == "Issued"]
    if not active:
        print("  No books are currently issued.")
        return

    book_map = get_book_map(books)
    member_map = get_member_map(members)
    print("Currently Issued Books:")
    print_borrowings_table(active, book_map, member_map)

    txn_id = input_non_empty("\nEnter Transaction ID to return: ").upper()
    target = None
    for txn in active:
        if txn["txn_id"].upper() == txn_id:
            target = txn
            break

    if target is None:
        print(f"  [Error] Active transaction '{txn_id}' not found.")
        return

    issue_dt = parse_date(target["issue_date"])
    due_dt = parse_date(target["due_date"])
    return_dt = input_date(
        "Enter Actual Return Date",
        default_date=max(date.today(), issue_dt),
        min_date=issue_dt,
    )

    days_borrowed = (return_dt - issue_dt).days
    overdue_days = max(0, (return_dt - due_dt).days)
    fine = round(overdue_days * FINE_PER_DAY, 2)

    target["return_date"] = return_dt.strftime(DATE_FORMAT)
    target["status"] = "Returned"
    target["overdue_days"] = overdue_days
    target["fine"] = fine

    idx = find_book_index(books, target["book_id"])
    if idx != -1:
        books[idx]["available_copies"] += 1

    save_books(books)
    save_borrowings(borrowings)

    book_title = (
        book_map[target["book_id"]]["title"]
        if target["book_id"] in book_map
        else target["book_id"]
    )
    print(f"\n  [Return Receipt - {target['txn_id']}]")
    print(f"  Book           : {book_title} ({target['book_id']})")
    print(f"  Issue Date     : {target['issue_date']}")
    print(f"  Due Date       : {target['due_date']}")
    print(f"  Return Date    : {target['return_date']}")
    print(f"  Days Borrowed  : {days_borrowed} day(s)")
    print(f"  Overdue Days   : {overdue_days} day(s)")
    print(f"  Overdue Fine   : {fine:.2f} (Rate: {FINE_PER_DAY:.2f}/day)")


def display_borrowings(books, members, borrowings):
    print_subheader("Borrowing Transactions")
    print("  1. All Transactions")
    print("  2. Currently Issued (Active)")
    print("  3. Currently Overdue (Unreturned)")
    print("  4. Returned Transactions")
    choice = input("Choose view [1]: ").strip() or "1"

    book_map = get_book_map(books)
    member_map = get_member_map(members)
    today = date.today()

    if choice == "1":
        records = borrowings
        label = "All Borrowing Transactions"
    elif choice == "2":
        records = [t for t in borrowings if t["status"] == "Issued"]
        label = "Currently Issued Books"
    elif choice == "3":
        records = [
            t
            for t in borrowings
            if t["status"] == "Issued" and parse_date(t["due_date"]) < today
        ]
        label = "Currently Overdue Books"
    elif choice == "4":
        records = [t for t in borrowings if t["status"] == "Returned"]
        label = "Returned Books"
    else:
        print("  [Error] Invalid option.")
        return

    print(f"\n{label} ({len(records)} record(s)):")
    print_borrowings_table(records, book_map, member_map)


# ---------------------------------------------------------------------------
# C. Library Analytics
# ---------------------------------------------------------------------------
def analytics_top_books(books, borrowings):
    print_subheader("Top 3 Most Borrowed Books")
    if not borrowings:
        print("  No borrowing records available.")
        return

    book_map = get_book_map(books)
    counts = Counter(txn["book_id"] for txn in borrowings)
    top3 = counts.most_common(3)

    for rank, (book_id, count) in enumerate(top3, start=1):
        title = book_map[book_id]["title"] if book_id in book_map else "Unknown Title"
        author = book_map[book_id]["author"] if book_id in book_map else "-"
        print(f"  {rank}. {title} by {author} ({book_id}) - {count} borrow(s)")


def analytics_most_active_member(members, borrowings):
    print_subheader("Most Active Library Member")
    if not borrowings:
        print("  No borrowing records available.")
        return

    member_map = get_member_map(members)
    counts = Counter(txn["member_id"] for txn in borrowings)
    max_count = max(counts.values())
    top_members = sorted(mid for mid, cnt in counts.items() if cnt == max_count)

    print(f"Highest Borrow Count: {max_count}")
    for mid in top_members:
        name = member_map[mid]["name"] if mid in member_map else "Unknown Member"
        print(f"  - {name} ({mid})")


def analytics_total_fines(borrowings):
    print_subheader("Total Overdue Fines Summary")
    collected_fines = sum(
        txn["fine"] for txn in borrowings if txn["status"] == "Returned"
    )
    overdue_returns = sum(
        1
        for txn in borrowings
        if txn["status"] == "Returned" and txn.get("overdue_days", 0) > 0
    )

    today = date.today()
    pending_fines = 0.0
    active_overdue = 0
    for txn in borrowings:
        if txn["status"] == "Issued":
            due_dt = parse_date(txn["due_date"])
            if today > due_dt:
                active_overdue += 1
                pending_fines += (today - due_dt).days * FINE_PER_DAY

    print(f"  Fine Rate per Overdue Day       : {FINE_PER_DAY:.2f}")
    print(f"  Overdue Returned Transactions   : {overdue_returns}")
    print(f"  Total Collected Overdue Fines   : {collected_fines:.2f}")
    print(f"  Currently Overdue Active Loans  : {active_overdue}")
    print(f"  Pending (Accrued) Overdue Fines : {pending_fines:.2f}")
    print(f"  Grand Total (Collected+Pending) : {collected_fines + pending_fines:.2f}")


def analytics_avg_duration(borrowings):
    print_subheader("Average Borrowing Duration")
    durations = []
    for txn in borrowings:
        if txn["status"] == "Returned" and txn.get("return_date"):
            issue_dt = parse_date(txn["issue_date"])
            ret_dt = parse_date(txn["return_date"])
            durations.append((ret_dt - issue_dt).days)

    if not durations:
        print("  No returned books yet to compute average borrowing duration.")
        return

    avg_days = sum(durations) / len(durations)
    print(f"  Completed Returns          : {len(durations)}")
    print(f"  Shortest Borrow Duration   : {min(durations)} day(s)")
    print(f"  Longest Borrow Duration    : {max(durations)} day(s)")
    print(f"  Average Borrowing Duration : {avg_days:.2f} day(s)")


def analytics_category_borrowings(books, borrowings):
    print_subheader("Category-wise Borrowing Statistics")
    if not borrowings:
        print("  No borrowing records available.")
        return

    book_map = get_book_map(books)
    cat_counts = Counter()
    for txn in borrowings:
        category = (
            book_map[txn["book_id"]]["category"]
            if txn["book_id"] in book_map
            else "Unknown"
        )
        cat_counts[category] += 1

    total = sum(cat_counts.values())
    print(f"{'Category':<20} {'Borrows':>8} {'Share':>9}")
    print("-" * 39)
    for category, count in cat_counts.most_common():
        pct = (count / total) * 100
        print(f"{truncate(category, 19):<20} {count:>8} {pct:>8.1f}%")
    print("-" * 39)
    print(f"{'TOTAL':<20} {total:>8} {'100.0%':>9}")


def analytics_never_borrowed(books, borrowings):
    print_subheader("Books That Have Never Been Borrowed")
    if not books:
        print("  No books in inventory.")
        return

    borrowed_ids = {txn["book_id"] for txn in borrowings}
    never_borrowed = [book for book in books if book["book_id"] not in borrowed_ids]
    print(f"Total never-borrowed titles: {len(never_borrowed)} of {len(books)}")
    print_books_table(never_borrowed)


def analytics_full_dashboard(books, members, borrowings):
    print_header("LIBRARY ANALYTICS DASHBOARD")
    print(
        f"Total Titles: {len(books)} | "
        f"Available Copies: {sum(b['available_copies'] for b in books)} | "
        f"Members: {len(members)} | "
        f"Transactions: {len(borrowings)}"
    )
    analytics_top_books(books, borrowings)
    analytics_most_active_member(members, borrowings)
    analytics_total_fines(borrowings)
    analytics_avg_duration(borrowings)
    analytics_category_borrowings(books, borrowings)
    analytics_never_borrowed(books, borrowings)


# ---------------------------------------------------------------------------
# D. Monthly Activity Report & Sample Data
# ---------------------------------------------------------------------------
def generate_monthly_report(books, members, borrowings):
    print_subheader("Generate Monthly Library Activity Report")
    default_month = date.today().strftime("%Y-%m")
    month = input_month("Enter report month", default_month)

    book_map = get_book_map(books)
    member_map = get_member_map(members)

    issued_in_month = [t for t in borrowings if t["issue_date"].startswith(month)]
    returned_in_month = [
        t
        for t in borrowings
        if t.get("return_date") and t["return_date"].startswith(month)
    ]
    overdue_returns = [t for t in returned_in_month if t.get("overdue_days", 0) > 0]
    fines_collected = sum(t.get("fine", 0.0) for t in returned_in_month)

    durations = [
        (parse_date(t["return_date"]) - parse_date(t["issue_date"])).days
        for t in returned_in_month
    ]
    avg_duration = (sum(durations) / len(durations)) if durations else 0.0

    today = date.today()
    active_now = [t for t in borrowings if t["status"] == "Issued"]
    active_overdue_now = [
        t for t in active_now if parse_date(t["due_date"]) < today
    ]

    top_books = Counter(t["book_id"] for t in issued_in_month).most_common(3)
    cat_counts = Counter(
        book_map[t["book_id"]]["category"]
        if t["book_id"] in book_map
        else "Unknown"
        for t in issued_in_month
    )
    member_counts = Counter(t["member_id"] for t in issued_in_month)

    lines = [
        "=" * 68,
        f"LIBRARYPRO - MONTHLY ACTIVITY REPORT ({month})".center(68),
        f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(68),
        "=" * 68,
        "",
        "1. INVENTORY & MEMBERSHIP SNAPSHOT",
        f"   Total Book Titles          : {len(books)}",
        f"   Total Available Copies     : {sum(b['available_copies'] for b in books)}",
        f"   Out-of-Stock Titles (0)    : {sum(1 for b in books if b['available_copies'] == 0)}",
        f"   Total Registered Members   : {len(members)}",
        f"   Currently Issued Loans     : {len(active_now)}",
        f"   Currently Overdue Loans    : {len(active_overdue_now)}",
        "",
        f"2. ACTIVITY SUMMARY FOR {month}",
        f"   Books Issued               : {len(issued_in_month)}",
        f"   Books Returned             : {len(returned_in_month)}",
        f"   Overdue Returns            : {len(overdue_returns)}",
        f"   Overdue Fines Collected    : {fines_collected:.2f}",
        f"   Avg. Borrowing Duration    : {avg_duration:.2f} day(s)",
        "",
        f"3. TOP 3 BORROWED BOOKS ({month})",
    ]

    if top_books:
        for rank, (bid, count) in enumerate(top_books, start=1):
            title = book_map[bid]["title"] if bid in book_map else bid
            lines.append(f"   {rank}. {title} ({bid}) - {count} borrow(s)")
    else:
        lines.append("   No books issued during this month.")

    lines.append("")
    lines.append(f"4. MOST ACTIVE MEMBER(S) ({month})")
    if member_counts:
        max_borrows = max(member_counts.values())
        for mid, cnt in sorted(member_counts.items()):
            if cnt == max_borrows:
                name = member_map[mid]["name"] if mid in member_map else mid
                lines.append(f"   - {name} ({mid}) - {cnt} borrow(s)")
    else:
        lines.append("   No borrowing activity during this month.")

    lines.append("")
    lines.append(f"5. CATEGORY-WISE BORROWINGS ({month})")
    if cat_counts:
        for cat, cnt in cat_counts.most_common():
            lines.append(f"   - {cat}: {cnt}")
    else:
        lines.append("   No borrowing activity during this month.")

    lines.append("")
    lines.append("=" * 68)

    report_text = "\n".join(lines)
    print("\n" + report_text)

    filename = f"library_report_{month.replace('-', '_')}.txt"
    filepath = os.path.join(BASE_DIR, filename)
    try:
        with open(filepath, mode="w", encoding="utf-8") as f:
            f.write(report_text + "\n")
        print(f"\n  [Saved] Report written to: {filepath}")
    except OSError as exc:
        print(f"\n  [Error] Could not write report file: {exc}")


def load_sample_data(books, members, borrowings):
    print_subheader("Load Sample Demo Data")
    if books or members or borrowings:
        confirm = input(
            "Existing records detected. Replace them with sample demo data? (y/N): "
        ).strip().lower()
        if confirm != "y":
            print("  Cancelled. Existing data kept unchanged.")
            return books, members, borrowings

    today = date.today()
    cur_m = today.replace(day=1)

    sample_books = [
        {"book_id": "B101", "title": "Python Crash Course", "author": "Eric Matthes", "category": "Programming", "price": 650.00, "available_copies": 4},
        {"book_id": "B102", "title": "Clean Code", "author": "Robert C. Martin", "category": "Programming", "price": 850.00, "available_copies": 0},
        {"book_id": "B103", "title": "Atomic Habits", "author": "James Clear", "category": "Self-Help", "price": 499.00, "available_copies": 3},
        {"book_id": "B104", "title": "Sapiens", "author": "Yuval Noah Harari", "category": "History", "price": 599.00, "available_copies": 2},
        {"book_id": "B105", "title": "A Brief History of Time", "author": "Stephen Hawking", "category": "Science", "price": 450.00, "available_copies": 5},
        {"book_id": "B106", "title": "The Alchemist", "author": "Paulo Coelho", "category": "Fiction", "price": 350.00, "available_copies": 3},
        {"book_id": "B107", "title": "Introduction to Algorithms", "author": "Thomas Cormen", "category": "Computer Science", "price": 1200.00, "available_copies": 1},
    ]

    sample_members = [
        {"member_id": "M001", "name": "Aarav Sharma", "contact": "9876543210", "email": "aarav@pes.edu", "join_date": "2026-08-10"},
        {"member_id": "M002", "name": "Diya Nair", "contact": "9876501234", "email": "diya@pes.edu", "join_date": "2026-09-02"},
        {"member_id": "M003", "name": "Rohan Kulkarni", "contact": "9988776655", "email": "rohan@pes.edu", "join_date": "2026-10-15"},
        {"member_id": "M004", "name": "Sneha Rao", "contact": "9123456780", "email": "sneha@pes.edu", "join_date": "2026-11-01"},
    ]

    d = lambda dt: dt.strftime(DATE_FORMAT)
    sample_borrowings = [
        {"txn_id": "TXN0001", "book_id": "B101", "member_id": "M001", "issue_date": d(cur_m), "due_date": d(cur_m + timedelta(days=14)), "return_date": d(cur_m + timedelta(days=10)), "status": "Returned", "overdue_days": 0, "fine": 0.0},
        {"txn_id": "TXN0002", "book_id": "B101", "member_id": "M002", "issue_date": d(today - timedelta(days=20)), "due_date": d(today - timedelta(days=6)), "return_date": d(today - timedelta(days=2)), "status": "Returned", "overdue_days": 4, "fine": round(4 * FINE_PER_DAY, 2)},
        {"txn_id": "TXN0003", "book_id": "B103", "member_id": "M001", "issue_date": d(today - timedelta(days=18)), "due_date": d(today - timedelta(days=4)), "return_date": d(today), "status": "Returned", "overdue_days": 4, "fine": round(4 * FINE_PER_DAY, 2)},
        {"txn_id": "TXN0004", "book_id": "B102", "member_id": "M003", "issue_date": d(today - timedelta(days=19)), "due_date": d(today - timedelta(days=5)), "return_date": None, "status": "Issued", "overdue_days": 0, "fine": 0.0},
        {"txn_id": "TXN0005", "book_id": "B103", "member_id": "M004", "issue_date": d(today - timedelta(days=3)), "due_date": d(today + timedelta(days=11)), "return_date": None, "status": "Issued", "overdue_days": 0, "fine": 0.0},
        {"txn_id": "TXN0006", "book_id": "B104", "member_id": "M001", "issue_date": d(cur_m), "due_date": d(cur_m + timedelta(days=14)), "return_date": d(cur_m + timedelta(days=7)), "status": "Returned", "overdue_days": 0, "fine": 0.0},
        {"txn_id": "TXN0007", "book_id": "B101", "member_id": "M003", "issue_date": d(today - timedelta(days=2)), "due_date": d(today + timedelta(days=12)), "return_date": None, "status": "Issued", "overdue_days": 0, "fine": 0.0},
    ]

    save_all(sample_books, sample_members, sample_borrowings, quiet=True)
    print(
        f"  [Success] Loaded {len(sample_books)} books, {len(sample_members)} members, "
        f"and {len(sample_borrowings)} borrowing transactions."
    )
    return sample_books, sample_members, sample_borrowings


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------
def book_inventory_menu(books):
    while True:
        print_header("A. BOOK INVENTORY MANAGEMENT")
        print("  1. Add New Book")
        print("  2. Display All Books")
        print("  3. Search Books (ID / Title / Author)")
        print("  4. Update Book Details")
        print("  5. Identify Books with Zero Available Copies")
        print("  6. Display Category-wise Book Collections")
        print("  0. Back to Main Menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_book(books)
        elif choice == "2":
            display_all_books(books)
        elif choice == "3":
            search_books(books)
        elif choice == "4":
            update_book(books)
        elif choice == "5":
            show_zero_copy_books(books)
        elif choice == "6":
            display_category_wise_books(books)
        elif choice == "0":
            break
        else:
            print("  [Error] Invalid choice. Please enter 0-6.")


def borrowing_menu(books, members, borrowings):
    while True:
        print_header("B. BORROWING MANAGEMENT")
        print("  1. Register Library Member")
        print("  2. Display All Members")
        print("  3. Issue a Book")
        print("  4. Process Book Return (with Overdue Fine)")
        print("  5. View Borrowing Transactions")
        print("  0. Back to Main Menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_member(members)
        elif choice == "2":
            display_all_members(members)
        elif choice == "3":
            issue_book(books, members, borrowings)
        elif choice == "4":
            return_book(books, members, borrowings)
        elif choice == "5":
            display_borrowings(books, members, borrowings)
        elif choice == "0":
            break
        else:
            print("  [Error] Invalid choice. Please enter 0-5.")


def analytics_menu(books, members, borrowings):
    while True:
        print_header("C. LIBRARY ANALYTICS")
        print("  1. Top 3 Most Borrowed Books")
        print("  2. Most Active Library Member")
        print("  3. Total Overdue Fines")
        print("  4. Average Borrowing Duration")
        print("  5. Category-wise Borrowing Statistics")
        print("  6. Books Never Borrowed")
        print("  7. Full Analytics Dashboard")
        print("  0. Back to Main Menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            analytics_top_books(books, borrowings)
        elif choice == "2":
            analytics_most_active_member(members, borrowings)
        elif choice == "3":
            analytics_total_fines(borrowings)
        elif choice == "4":
            analytics_avg_duration(borrowings)
        elif choice == "5":
            analytics_category_borrowings(books, borrowings)
        elif choice == "6":
            analytics_never_borrowed(books, borrowings)
        elif choice == "7":
            analytics_full_dashboard(books, members, borrowings)
        elif choice == "0":
            break
        else:
            print("  [Error] Invalid choice. Please enter 0-7.")


def reports_menu(books, members, borrowings):
    while True:
        print_header("D. REPORTS & DATA MANAGEMENT")
        print("  1. Generate Monthly Library Activity Report (.txt)")
        print("  2. Save All Data Now (CSV / JSON)")
        print("  3. Reload Previous Records from Files")
        print("  4. Load Sample Demo Data")
        print("  0. Back to Main Menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            generate_monthly_report(books, members, borrowings)
        elif choice == "2":
            save_all(books, members, borrowings)
        elif choice == "3":
            books = load_books()
            members = load_members()
            borrowings = load_borrowings()
            print(
                f"  [Reloaded] {len(books)} books, {len(members)} members, "
                f"{len(borrowings)} borrowing record(s)."
            )
        elif choice == "4":
            books, members, borrowings = load_sample_data(books, members, borrowings)
        elif choice == "0":
            return books, members, borrowings
        else:
            print("  [Error] Invalid choice. Please enter 0-4.")


def main():
    books = load_books()
    members = load_members()
    borrowings = load_borrowings()

    print_header("WELCOME TO LIBRARYPRO")
    print("Library Book & Borrowing Management System".center(68))
    print(
        f"Loaded: {len(books)} book(s) | {len(members)} member(s) | "
        f"{len(borrowings)} borrowing record(s)".center(68)
    )
    print(f"Data Folder: {BASE_DIR}")
    print(f"Default Loan Period: {DEFAULT_LOAN_DAYS} days | Fine Rate: {FINE_PER_DAY:.2f}/day")

    while True:
        print_header("MAIN MENU")
        print("  1. Book Inventory Management")
        print("  2. Borrowing Management")
        print("  3. Library Analytics")
        print("  4. Reports & Data Management")
        print("  0. Save & Exit")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            book_inventory_menu(books)
        elif choice == "2":
            borrowing_menu(books, members, borrowings)
        elif choice == "3":
            analytics_menu(books, members, borrowings)
        elif choice == "4":
            books, members, borrowings = reports_menu(books, members, borrowings)
        elif choice == "0":
            save_all(books, members, borrowings)
            print("Thank you for using LibraryPro. Goodbye!")
            break
        else:
            print("  [Error] Invalid choice. Please enter 0-4.")


if __name__ == "__main__":
    main()
