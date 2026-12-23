"""
LibraryPro - Library Book & Borrowing Management System
Problem Statement 12 (UE26CS151A Hackathon Level 3)

Features:
  A. Book Inventory Management (add, display, search, update, zero-copy, category-wise)
  B. Borrowing Management (register members, issue, return, overdue fine calculation)
  C. Library Analytics (top 3, active member, total fines, avg duration, category stats, never borrowed)
  D. Reports & Data Management (CSV for books & members, JSON for borrowings, monthly TXT report)

Run this file in Python IDLE (press F5) or terminal: python library_pro.py
"""

import csv
import json
import os
from datetime import date, datetime, timedelta


# File names and settings used across the program
BOOKS_FILE = "books.csv"
MEMBERS_FILE = "members.csv"
BORROWINGS_FILE = "borrowings.json"
DATE_FORMAT = "%Y-%m-%d"
LOAN_DAYS = 14     # Number of days a member can keep a book
FINE_PER_DAY = 5   # Fine (Rs.) charged for each overdue day


class Library:

    def __init__(self):
        # Three lists of dictionaries store all library records in memory
        self.books = []       # Book records from books.csv
        self.members = []     # Member records from members.csv
        self.borrowings = []  # Borrowing records from borrowings.json

        # Load any previously saved records when the program starts
        self.load_books()
        self.load_members()
        self.load_borrowings()

    # ==================================
    # D. DATA MANAGEMENT (CSV & JSON)
    # ==================================

    # Save all books to books.csv
    def save_books(self):
        fields = ["book_id", "title", "author", "category", "price", "available_copies"]

        with open(BOOKS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()         # Write column names on row 1
            writer.writerows(self.books) # Write every book dictionary as a row

    # Load books from books.csv (if the file already exists)
    def load_books(self):
        if os.path.exists(BOOKS_FILE):
            with open(BOOKS_FILE, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    # CSV stores everything as text, so convert numeric fields back
                    row["price"] = float(row["price"])
                    row["available_copies"] = int(row["available_copies"])
                    self.books.append(row)

    # Save all members to members.csv
    def save_members(self):
        fields = ["member_id", "name", "phone"]

        with open(MEMBERS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.members)

    # Load members from members.csv (if the file already exists)
    def load_members(self):
        if os.path.exists(MEMBERS_FILE):
            with open(MEMBERS_FILE, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    self.members.append(row)

    # Save all borrowing transactions to borrowings.json
    def save_borrowings(self):
        with open(BORROWINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(self.borrowings, file, indent=2)

    # Load borrowing transactions from borrowings.json (if it exists)
    def load_borrowings(self):
        if os.path.exists(BORROWINGS_FILE):
            with open(BORROWINGS_FILE, "r", encoding="utf-8") as file:
                self.borrowings = json.load(file)

    # Small helper: read a YYYY-MM-DD date (pressing Enter uses today's date)
    def read_date(self, prompt):
        while True:
            text = input(prompt + " (YYYY-MM-DD, Enter for today): ").strip()

            if text == "":
                return date.today()

            try:
                return datetime.strptime(text, DATE_FORMAT).date()
            except ValueError:
                print("Invalid date format! Please use YYYY-MM-DD.")

    # Small helper: print one book neatly
    def print_book(self, book):
        print("\nBook ID          :", book["book_id"])
        print("Title            :", book["title"])
        print("Author           :", book["author"])
        print("Category         :", book["category"])
        print("Price            : Rs.", book["price"])
        print("Available Copies :", book["available_copies"])

    # Small helper: find a book dictionary by its ID
    def find_book(self, book_id):
        for book in self.books:
            if book["book_id"].upper() == book_id.upper():
                return book
        return None

    # Small helper: find a member dictionary by their ID
    def find_member(self, member_id):
        for member in self.members:
            if member["member_id"].upper() == member_id.upper():
                return member
        return None

    # ==================================
    # A. BOOK INVENTORY MANAGEMENT
    # ==================================

    # 1. Add a new book to inventory
    def add_book(self):
        book_id = input("Enter Book ID (e.g., B107): ").strip().upper()

        # Prevent empty or duplicate Book IDs
        if book_id == "":
            print("Book ID cannot be empty!")
            return

        if self.find_book(book_id) is not None:
            print("Book ID already exists!")
            return

        title = input("Enter Title: ").strip()
        author = input("Enter Author: ").strip()
        category = input("Enter Category: ").strip()

        # Validate that price and copies are non-negative numbers
        try:
            price = float(input("Enter Price: "))
            copies = int(input("Enter Available Copies: "))

            if price < 0 or copies < 0:
                print("Price and copies cannot be negative!")
                return
        except ValueError:
            print("Please enter valid numbers for price and copies!")
            return

        book = {
            "book_id": book_id,
            "title": title,
            "author": author,
            "category": category,
            "price": price,
            "available_copies": copies
        }

        self.books.append(book)
        self.save_books()   # Save updated list to books.csv

        print("Book added successfully!")

    # 2. Display all books in the library
    def display_books(self):
        if len(self.books) == 0:
            print("No books available!")
            return

        print("\n--- ALL BOOKS ---")
        for book in self.books:
            self.print_book(book)

    # 3. Search books by ID, title, or author (case-insensitive)
    def search_book(self):
        keyword = input("Enter Book ID, Title or Author: ").strip().lower()
        found = False

        for book in self.books:
            if (keyword in book["book_id"].lower()
                or keyword in book["title"].lower()
                or keyword in book["author"].lower()):

                self.print_book(book)
                found = True

        if not found:
            print("No matching book found!")

    # 4. Update existing book details (press Enter to keep old value)
    def update_book(self):
        book_id = input("Enter Book ID to update: ").strip()
        book = self.find_book(book_id)

        if book is None:
            print("Book not found!")
            return

        print("Press Enter to keep the current value.")

        new_title = input("New Title [" + book["title"] + "]: ").strip()
        new_author = input("New Author [" + book["author"] + "]: ").strip()
        new_category = input("New Category [" + book["category"] + "]: ").strip()
        new_price = input("New Price [" + str(book["price"]) + "]: ").strip()
        new_copies = input("New Copies [" + str(book["available_copies"]) + "]: ").strip()

        # Validate numeric fields only if the user typed something new
        try:
            if new_price != "":
                price_value = float(new_price)
                if price_value < 0:
                    print("Price cannot be negative! Update cancelled.")
                    return
                book["price"] = price_value

            if new_copies != "":
                copies_value = int(new_copies)
                if copies_value < 0:
                    print("Copies cannot be negative! Update cancelled.")
                    return
                book["available_copies"] = copies_value
        except ValueError:
            print("Invalid number entered! Update cancelled.")
            return

        if new_title != "":
            book["title"] = new_title
        if new_author != "":
            book["author"] = new_author
        if new_category != "":
            book["category"] = new_category

        self.save_books()
        print("Book updated successfully!")

    # 5. Identify books with zero available copies
    def unavailable_books(self):
        found = False

        print("\n--- BOOKS WITH ZERO AVAILABLE COPIES ---")
        for book in self.books:
            if book["available_copies"] == 0:
                print(book["book_id"], "-", book["title"])
                found = True

        if not found:
            print("All books have copies available!")

    # 6. Display books grouped category by category
    def category_books(self):
        if len(self.books) == 0:
            print("No books available!")
            return

        # Collect unique category names first
        categories = []
        for book in self.books:
            if book["category"] not in categories:
                categories.append(book["category"])

        # Print every book under its matching category
        for category in categories:
            print("\nCategory:", category)

            for book in self.books:
                if book["category"] == category:
                    print("  -", book["book_id"], ":", book["title"],
                          "(Copies:", book["available_copies"], ")")

    # ==================================
    # B. BORROWING MANAGEMENT
    # ==================================

    # 1. Register a new library member
    def register_member(self):
        member_id = input("Enter Member ID (e.g., M005): ").strip().upper()

        if member_id == "":
            print("Member ID cannot be empty!")
            return

        if self.find_member(member_id) is not None:
            print("Member ID already exists!")
            return

        name = input("Enter Member Name: ").strip()
        phone = input("Enter Phone Number: ").strip()

        member = {
            "member_id": member_id,
            "name": name,
            "phone": phone
        }

        self.members.append(member)
        self.save_members()   # Save updated list to members.csv

        print("Member registered successfully!")

    # 2, 3 and 4. Issue a book to a registered member with dates
    def issue_book(self):
        member_id = input("Enter Member ID: ").strip().upper()
        book_id = input("Enter Book ID: ").strip().upper()

        # Check that both the member and book exist
        member = self.find_member(member_id)
        book = self.find_book(book_id)

        if member is None:
            print("Member not registered!")
            return

        if book is None:
            print("Book not found!")
            return

        # Check that at least one copy is available
        if book["available_copies"] <= 0:
            print("Sorry, no copies available!")
            return

        # Prevent issuing the same book twice to the same member before return
        for txn in self.borrowings:
            if (txn["member_id"] == member_id
                and txn["book_id"] == book_id
                and txn["status"] == "Issued"):

                print("This member already has this book issued!")
                return

        # Record issue date and calculate due date (issue date + 14 days)
        issue_date = self.read_date("Enter Issue Date")
        due_date = issue_date + timedelta(days=LOAN_DAYS)

        # Create a simple unique transaction ID (T1, T2, T3, ...)
        txn_id = "T" + str(len(self.borrowings) + 1)

        transaction = {
            "txn_id": txn_id,
            "book_id": book_id,
            "member_id": member_id,
            "issue_date": str(issue_date),
            "due_date": str(due_date),
            "return_date": None,
            "status": "Issued",
            "overdue_days": 0,
            "fine": 0
        }

        self.borrowings.append(transaction)

        # Reduce available copies by 1
        book["available_copies"] -= 1

        self.save_books()
        self.save_borrowings()

        print("\nBook issued successfully!")
        print("Transaction ID :", txn_id)
        print("Issue Date     :", issue_date)
        print("Due Date       :", due_date)

    # 5 and 6. Process a book return and calculate any overdue fine
    def return_book(self):
        # Show currently issued books first so it is easy to pick a transaction
        active_found = False
        print("\n--- CURRENTLY ISSUED BOOKS ---")
        for txn in self.borrowings:
            if txn["status"] == "Issued":
                print(txn["txn_id"], "| Book:", txn["book_id"],
                      "| Member:", txn["member_id"],
                      "| Due:", txn["due_date"])
                active_found = True

        if not active_found:
            print("No books are currently issued!")
            return

        txn_id = input("\nEnter Transaction ID to return: ").strip().upper()

        for txn in self.borrowings:
            if txn["txn_id"].upper() == txn_id and txn["status"] == "Issued":

                issue_date = date.fromisoformat(txn["issue_date"])
                due_date = date.fromisoformat(txn["due_date"])
                return_date = self.read_date("Enter Return Date")

                # Return date cannot be earlier than the issue date
                if return_date < issue_date:
                    print("Return date cannot be before issue date!")
                    return

                # Calculate late days (0 if returned on or before due date)
                overdue_days = (return_date - due_date).days
                if overdue_days < 0:
                    overdue_days = 0

                # Multiply late days by fine per day
                fine = overdue_days * FINE_PER_DAY

                # Update transaction record
                txn["return_date"] = str(return_date)
                txn["status"] = "Returned"
                txn["overdue_days"] = overdue_days
                txn["fine"] = fine

                # Add the returned copy back to inventory
                book = self.find_book(txn["book_id"])
                if book is not None:
                    book["available_copies"] += 1

                self.save_books()
                self.save_borrowings()

                print("\nBook returned successfully!")
                print("Return Date  :", return_date)
                print("Overdue Days :", overdue_days)
                print("Fine         : Rs.", fine)
                return

        print("Active transaction not found!")

    # ==================================
    # C. LIBRARY ANALYTICS
    # ==================================

    # 1. Display the top 3 most borrowed books
    def top_books(self):
        if len(self.borrowings) == 0:
            print("No borrowing records yet!")
            return

        # Count how many times each book_id appears in borrowings
        counts = {}
        for txn in self.borrowings:
            bid = txn["book_id"]
            if bid not in counts:
                counts[bid] = 0
            counts[bid] += 1

        # Sort books by borrow count (highest first) and take the first 3
        sorted_books = sorted(counts.items(), key=lambda item: item[1], reverse=True)

        print("\n--- TOP 3 MOST BORROWED BOOKS ---")
        rank = 1
        for bid, count in sorted_books[:3]:
            book = self.find_book(bid)
            title = book["title"] if book is not None else bid
            print(rank, ".", title, "(", bid, ") -", count, "time(s)")
            rank += 1

    # 2. Identify the most active library member(s)
    def active_member(self):
        if len(self.borrowings) == 0:
            print("No borrowing records yet!")
            return

        # Count total borrowings per member_id
        counts = {}
        for txn in self.borrowings:
            mid = txn["member_id"]
            if mid not in counts:
                counts[mid] = 0
            counts[mid] += 1

        # Find the highest borrow count
        max_count = max(counts.values())

        print("\n--- MOST ACTIVE MEMBER(S) ---")
        print("Books Borrowed:", max_count)

        # Print every member who has that highest count (handles ties too)
        for mid in counts:
            if counts[mid] == max_count:
                member = self.find_member(mid)
                name = member["name"] if member is not None else mid
                print("  -", name, "(", mid, ")")

    # 3. Calculate total overdue fines collected
    def total_fines(self):
        total = 0

        for txn in self.borrowings:
            total += txn["fine"]

        print("Total Overdue Fines Collected: Rs.", total)

    # 4. Calculate average borrowing duration for returned books
    def average_duration(self):
        total_days = 0
        count = 0

        for txn in self.borrowings:
            if txn["status"] == "Returned":
                issue_date = date.fromisoformat(txn["issue_date"])
                return_date = date.fromisoformat(txn["return_date"])

                total_days += (return_date - issue_date).days
                count += 1

        if count == 0:
            print("No returned books yet!")
            return

        average = total_days / count
        print("Average Borrowing Duration:", round(average, 2), "days")

    # 5. Display category-wise borrowing statistics
    def category_statistics(self):
        if len(self.borrowings) == 0:
            print("No borrowing records yet!")
            return

        counts = {}

        # Match each borrowing transaction to its book's category
        for txn in self.borrowings:
            book = self.find_book(txn["book_id"])
            category = book["category"] if book is not None else "Unknown"

            if category not in counts:
                counts[category] = 0
            counts[category] += 1

        print("\n--- CATEGORY-WISE BORROWING STATISTICS ---")
        for category in counts:
            print(category, ":", counts[category], "borrow(s)")

    # 6. Identify books that have never been borrowed
    def never_borrowed(self):
        # Collect all book IDs that appear in borrowing records
        borrowed_ids = []
        for txn in self.borrowings:
            if txn["book_id"] not in borrowed_ids:
                borrowed_ids.append(txn["book_id"])

        print("\n--- BOOKS NEVER BORROWED ---")
        found = False

        for book in self.books:
            if book["book_id"] not in borrowed_ids:
                print(book["book_id"], "-", book["title"])
                found = True

        if not found:
            print("All books have been borrowed at least once!")

    # ==================================
    # D. MONTHLY LIBRARY ACTIVITY REPORT
    # ==================================

    def monthly_report(self):
        default_month = date.today().strftime("%Y-%m")
        month = input("Enter Month (YYYY-MM) [Enter for " + default_month + "]: ").strip()

        if month == "":
            month = default_month

        # Make sure the month format is valid (prevents invalid filenames)
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            print("Invalid month format! Please use YYYY-MM.")
            return

        issued = 0
        returned = 0
        overdue = 0
        fines = 0

        for txn in self.borrowings:
            if txn["issue_date"].startswith(month):
                issued += 1

            if (txn["return_date"] is not None
                and txn["return_date"].startswith(month)):

                returned += 1
                fines += txn["fine"]

                if txn["overdue_days"] > 0:
                    overdue += 1

        # Build the report text so we can both display it and save it to a .txt file
        lines = [
            "===== MONTHLY LIBRARY REPORT =====",
            "Month                 : " + month,
            "Total Book Titles     : " + str(len(self.books)),
            "Total Members         : " + str(len(self.members)),
            "Books Issued          : " + str(issued),
            "Books Returned        : " + str(returned),
            "Overdue Returns       : " + str(overdue),
            "Fines Collected       : Rs. " + str(fines)
        ]

        report = "\n".join(lines)
        print("\n" + report)

        # Save the report to a text file (example: report_2026-12.txt)
        filename = "report_" + month + ".txt"
        with open(filename, "w", encoding="utf-8") as file:
            file.write(report + "\n")

        print("Report saved to:", filename)

    # ==================================
    # MAIN MENU
    # ==================================

    def menu(self):
        print("Loaded", len(self.books), "book(s),",
              len(self.members), "member(s),",
              len(self.borrowings), "borrowing(s).")

        while True:
            print("\n========== LIBRARY MANAGEMENT ==========")
            print("1.  Add Book")
            print("2.  Display All Books")
            print("3.  Search Book")
            print("4.  Update Book")
            print("5.  Unavailable Books (0 Copies)")
            print("6.  Category-wise Books")
            print("7.  Register Member")
            print("8.  Issue Book")
            print("9.  Return Book (with Fine)")
            print("10. Top 3 Borrowed Books")
            print("11. Most Active Member")
            print("12. Total Overdue Fines")
            print("13. Average Borrowing Duration")
            print("14. Category-wise Statistics")
            print("15. Books Never Borrowed")
            print("16. Monthly Report")
            print("17. Exit (Save All)")

            choice = input("Enter Your Choice: ").strip()

            if choice == "1":
                self.add_book()

            elif choice == "2":
                self.display_books()

            elif choice == "3":
                self.search_book()

            elif choice == "4":
                self.update_book()

            elif choice == "5":
                self.unavailable_books()

            elif choice == "6":
                self.category_books()

            elif choice == "7":
                self.register_member()

            elif choice == "8":
                self.issue_book()

            elif choice == "9":
                self.return_book()

            elif choice == "10":
                self.top_books()

            elif choice == "11":
                self.active_member()

            elif choice == "12":
                self.total_fines()

            elif choice == "13":
                self.average_duration()

            elif choice == "14":
                self.category_statistics()

            elif choice == "15":
                self.never_borrowed()

            elif choice == "16":
                self.monthly_report()

            elif choice == "17":
                # Save all three files once more before closing
                self.save_books()
                self.save_members()
                self.save_borrowings()
                print("All data saved to CSV and JSON. Goodbye!")
                break

            else:
                print("Invalid Choice! Please enter a number from 1 to 17.")


# Create Library object and run the menu
if __name__ == "__main__":
    library = Library()
    library.menu()
