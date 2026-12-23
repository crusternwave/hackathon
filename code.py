1
import csv
import json
import os
from datetime import date, timedelta


class Library:

    def __init__(self):
        self.books = []
        self.members = []
        self.transactions = []

        self.load_books()
        self.load_members()
        self.load_transactions()

    # ==================================
    # D. DATA MANAGEMENT
    # ==================================

    # Save books in CSV
    def save_books(self):
        with open("books.csv", "w", newline="") as file:
            fields = ["id", "title", "author", "category",
                      "price", "copies", "borrow_count"]

            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.books)

    # Load books from CSV
    def load_books(self):
        if os.path.exists("books.csv"):
            with open("books.csv", "r") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    row["id"] = int(row["id"])
                    row["price"] = float(row["price"])
                    row["copies"] = int(row["copies"])
                    row["borrow_count"] = int(row["borrow_count"])

                    self.books.append(row)

    # Save members in JSON
    def save_members(self):
        with open("members.json", "w") as file:
            json.dump(self.members, file, indent=4)

    # Load members from JSON
    def load_members(self):
        if os.path.exists("members.json"):
            with open("members.json", "r") as file:
                self.members = json.load(file)

    # Save borrowing transactions in JSON
    def save_transactions(self):
        with open("transactions.json", "w") as file:
            json.dump(self.transactions, file, indent=4)

    # Load borrowing transactions from JSON
    def load_transactions(self):
        if os.path.exists("transactions.json"):
            with open("transactions.json", "r") as file:
                self.transactions = json.load(file)

    # ==================================
    # A. BOOK INVENTORY MANAGEMENT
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

    # ==================================
    # B. BORROWING MANAGEMENT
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

    # ==================================
    # C. LIBRARY ANALYTICS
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

    # ==================================
    # D. MONTHLY LIBRARY REPORT
    # ==================================

    def monthly_report(self):
        month = input("Enter Month (YYYY-MM): ")

        issued = 0
        returned = 0
        fine = 0

        for t in self.transactions:

            if t["issue_date"].startswith(month):
                issued += 1

            if (t["return_date"] is not None
                and t["return_date"].startswith(month)):

                returned += 1
                fine += t["fine"]

        print("\n===== MONTHLY LIBRARY REPORT =====")
        print("Month:", month)
        print("Books Issued:", issued)
        print("Books Returned:", returned)
        print("Fines Collected: Rs.", fine)

    # ==================================
    # MAIN MENU
    # ==================================

    def menu(self):

        while True:

            print("\n========== LIBRARY MANAGEMENT ==========")
            print("1. Add Book")
            print("2. Display All Books")
            print("3. Search Book")
            print("4. Update Book")
            print("5. Unavailable Books")
            print("6. Category-wise Books")
            print("7. Register Member")
            print("8. Issue Book")
            print("9. Return Book")
            print("10. Top 3 Borrowed Books")
            print("11. Most Active Member")
            print("12. Total Overdue Fines")
            print("13. Average Borrowing Duration")
            print("14. Category-wise Statistics")
            print("15. Books Never Borrowed")
            print("16. Monthly Report")
            print("17. Exit")

            choice = int(input("Enter Your Choice: "))

            if choice == 1:
                self.add_book()

            elif choice == 2:
                self.display_books()

            elif choice == 3:
                self.search_book()

            elif choice == 4:
                self.update_book()

            elif choice == 5:
                self.unavailable_books()

            elif choice == 6:
                self.category_books()

            elif choice == 7:
                self.register_member()

            elif choice == 8:
                self.issue_book()

            elif choice == 9:
                self.return_book()

            elif choice == 10:
                self.top_books()

            elif choice == 11:
                self.active_member()

            elif choice == 12:
                self.total_fines()

            elif choice == 13:
                self.average_duration()

            elif choice == 14:
                self.category_statistics()

            elif choice == 15:
                self.never_borrowed()

            elif choice == 16:
                self.monthly_report()

            elif choice == 17:
                print("Thank you for using Library Management!")
                break

            else:
                print("Invalid Choice!")


# Create object and run program

library = Library()
library.menu()













    




    

    
