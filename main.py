# ==========================================
# LIBRATRACK - COLLEGE LIBRARY MANAGEMENT
# ==========================================

from datetime import datetime, timedelta
import os
# Get the folder where main.py is located
DATA_FOLDER = os.path.dirname(os.path.abspath(__file__))

BOOKS_FILE = os.path.join(DATA_FOLDER, "books.txt")
MEMBERS_FILE = os.path.join(DATA_FOLDER, "members.txt")

# ==========================================
# CLASS 1: BOOK
# ==========================================

class Book:

    def __init__(self, book_id, title, author, category):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.is_available = True
        self.borrow_count = 0
        self.issue_date = None
        self.due_date = None
        self.issued_to = None

    def display_book(self):

        print("Book ID:", self.book_id)
        print("Title:", self.title)
        print("Author:", self.author)
        print("Category:", self.category)

        if self.is_available:
            print("Status: Available")
        else:
            print("Status: Borrowed")
            print("Due Date:", self.due_date.strftime("%d-%m-%Y"))

        print("Times Borrowed:", self.borrow_count)
        print("--------------------------------")


# ==========================================
# CLASS 2: MEMBER
# ==========================================

class Member:

    def __init__(self, member_id, name):
        self.member_id = member_id
        self.name = name
        self.borrowed_books = []

    def display_member(self):

        print("Member ID:", self.member_id)
        print("Name:", self.name)
        print("Books Borrowed:", len(self.borrowed_books))
        print("--------------------------------")


# ==========================================
# CLASS 3: LIBRARY
# ==========================================

class Library:

    def __init__(self):
        self.books = []
        self.members = []

    # ADD BOOK

    def add_book(self, book):
        self.books.append(book)
        self.save_data()
        print("Book added successfully!")

    # REGISTER MEMBER

    def register_member(self, member):
        self.members.append(member)
        self.save_data()
        print("Member registered successfully!")

    # DISPLAY BOOKS

    def display_books(self):

        if len(self.books) == 0:
            print("No books available.")

        else:
            for book in self.books:
                book.display_book()

    # DISPLAY MEMBERS

    def display_members(self):

        if len(self.members) == 0:
            print("No members registered.")

        else:
            for member in self.members:
                member.display_member()

    # SEARCH BOOK

    def search_book(self, search_name):

        found = False

        for book in self.books:

            if (search_name.lower() in book.title.lower()
                    or search_name.lower() in book.author.lower()
                    or search_name.lower() in book.category.lower()):

                book.display_book()
                found = True

        if not found:
            print("No matching book found.")

    # ISSUE BOOK

    def issue_book(self, book_id, member_id):

        selected_book = None
        selected_member = None

        for book in self.books:
            if book.book_id.lower() == book_id.lower():
                selected_book = book

        for member in self.members:
            if member.member_id.lower() == member_id.lower():
                selected_member = member

        if selected_book is None:
            print("Book ID not found.")

        elif selected_member is None:
            print("Member ID not found.")

        elif not selected_book.is_available:
            print("Book is already borrowed.")

        elif len(selected_member.borrowed_books) >= 3:
            print("Borrowing limit reached. Maximum 3 books.")

        else:
            selected_book.is_available = False
            selected_book.borrow_count += 1

            selected_book.issue_date = datetime.now()
            selected_book.due_date = selected_book.issue_date + timedelta(days=14)

            selected_book.issued_to = selected_member.member_id

            selected_member.borrowed_books.append(selected_book.book_id)

            self.save_data()

            print("\nBook issued successfully!")
            print("Issue Date:", selected_book.issue_date.strftime("%d-%m-%Y"))
            print("Due Date:", selected_book.due_date.strftime("%d-%m-%Y"))

    # RETURN BOOK

    def return_book(self, book_id, member_id):

        selected_book = None
        selected_member = None

        for book in self.books:
            if book.book_id.lower() == book_id.lower():
                selected_book = book

        for member in self.members:
            if member.member_id.lower() == member_id.lower():
                selected_member = member

        if selected_book is None:
            print("Book ID not found.")

        elif selected_member is None:
            print("Member ID not found.")

        elif book_id.lower() not in [b.lower() for b in selected_member.borrowed_books]:
            print("This member has not borrowed this book.")

        elif selected_book.issued_to != selected_member.member_id:
            print("This book was issued to another member.")

        else:
            return_date = datetime.now()

            late_days = (return_date.date() - selected_book.due_date.date()).days

            if late_days > 0:
                fine = late_days * 5
            else:
                fine = 0

            selected_book.is_available = True
            selected_book.issue_date = None
            selected_book.due_date = None
            selected_book.issued_to = None

            selected_member.borrowed_books.remove(selected_book.book_id)

            self.save_data()

            print("\nBook returned successfully!")
            print("Return Date:", return_date.strftime("%d-%m-%Y"))
            print("Late Days:", max(0, late_days))
            print("Total Fine: Rs.", fine)

    # VIEW OVERDUE BOOKS

    def view_overdue_books(self):

        today = datetime.now().date()
        found = False

        print("\n===== OVERDUE BOOKS =====")

        for book in self.books:

            if not book.is_available:

                if book.due_date.date() < today:

                    late_days = (today - book.due_date.date()).days
                    fine = late_days * 5

                    print("Book:", book.title)
                    print("Book ID:", book.book_id)
                    print("Issued To:", book.issued_to)
                    print("Due Date:", book.due_date.strftime("%d-%m-%Y"))
                    print("Late Days:", late_days)
                    print("Current Fine: Rs.", fine)
                    print("------------------------")

                    found = True

        if not found:
            print("No overdue books found.")

    # SAVE DATA TO FILES

    def save_data(self):

        # Save book records

        with open(BOOKS_FILE, "w") as file:

            for book in self.books:

                if book.issue_date is None:
                    issue_date = ""
                    due_date = ""

                else:
                    issue_date = book.issue_date.strftime("%d-%m-%Y")
                    due_date = book.due_date.strftime("%d-%m-%Y")

                record = (
                    book.book_id + "|" +
                    book.title + "|" +
                    book.author + "|" +
                    book.category + "|" +
                    str(book.is_available) + "|" +
                    str(book.borrow_count) + "|" +
                    issue_date + "|" +
                    due_date + "|" +
                    str(book.issued_to) + "\n"
                )

                file.write(record)

        # Save member records

        with open(MEMBERS_FILE, "w") as file:

            for member in self.members:

                record = member.member_id + "|" + member.name + "\n"
                file.write(record)

        print("Library data saved successfully!")


    # LOAD DATA FROM FILES

    def load_data(self):

        # Load books

        try:

            with open("books.txt", "r") as file:

                for line in file:

                    if line.strip() == "":
                        continue

                    data = line.strip().split("|")

                    book = Book(data[0], data[1], data[2], data[3])

                    book.is_available = data[4] == "True"
                    book.borrow_count = int(data[5])

                    if data[6] != "":
                        book.issue_date = datetime.strptime(data[6], "%d-%m-%Y")
                        book.due_date = datetime.strptime(data[7], "%d-%m-%Y")

                    if data[8] != "None":
                        book.issued_to = data[8]

                    self.books.append(book)

        except FileNotFoundError:
            print("No previous book records found.")


    # LOAD DATA FROM FILES

    def load_data(self):

        # Load books

        try:

            with open(BOOKS_FILE, "r") as file:

                for line in file:

                    if line.strip() == "":
                        continue

                    data = line.strip().split("|")

                    if len(data) != 9:
                        print("Invalid book record skipped.")
                        continue

                    book = Book(data[0], data[1], data[2], data[3])

                    book.is_available = data[4] == "True"
                    book.borrow_count = int(data[5])

                    if data[6] != "":
                        book.issue_date = datetime.strptime(data[6], "%d-%m-%Y")
                        book.due_date = datetime.strptime(data[7], "%d-%m-%Y")

                    if data[8] != "None":
                        book.issued_to = data[8]

                    self.books.append(book)

        except FileNotFoundError:
            print("No previous book records found.")

        except (ValueError, IndexError):
            print("Some book records could not be loaded.")

        # Load members

        try:

            with open(MEMBERS_FILE, "r") as file:

                for line in file:

                    if line.strip() == "":
                        continue

                    data = line.strip().split("|")

                    if len(data) != 2:
                        print("Invalid member record skipped.")
                        continue

                    member = Member(data[0], data[1])
                    self.members.append(member)

        except FileNotFoundError:
            print("No previous member records found.")

        # Restore borrowed book lists

        for book in self.books:

            if not book.is_available:

                for member in self.members:

                    if member.member_id.lower() == book.issued_to.lower():
                        member.borrowed_books.append(book.book_id)

        print("Library data loaded successfully!")



# ==========================================
# STARTING LIBRATRACK
# ==========================================

def create_library():

    library = Library()

    # Load previously saved records
    library.load_data()

    # Add sample records only when library is empty
    if len(library.books) == 0 and len(library.members) == 0:

        book1 = Book("B101", "Python Crash Course", "Eric Matthes", "Programming")
        book2 = Book("B102", "Clean Code", "Robert Martin", "Technology")
        book3 = Book("B103", "Atomic Habits", "James Clear", "Self Help")

        library.add_book(book1)
        library.add_book(book2)
        library.add_book(book3)

        member1 = Member("M101", "Risa")
        member2 = Member("M102", "Veedhi")
        member3 = Member("M103", "Baljeet")
        member4 = Member("M104", "Sarvambh")

        library.register_member(member1)
        library.register_member(member2)
        library.register_member(member3)
        library.register_member(member4)

    return library


# ==========================================
# MAIN MENU
# ==========================================

def run_console():

    library = create_library()

    while True:

        print("\n================================")
        print("       WELCOME TO LIBRATRACK")
        print("   COLLEGE LIBRARY MANAGEMENT")
        print("================================")

        print("1. Display All Books")
        print("2. Display All Members")
        print("3. Search Book")
        print("4. Issue Book")
        print("5. Return Book")
        print("6. View Overdue Books")
        print("7. Exit")
        print("8. Add New Book")
        print("9. Register New Member")

        try:
            choice = input("\nEnter your choice: ").strip()
        except EOFError:
            print("\nInput ended unexpectedly. Exiting LIBRATRACK.")
            break

        if choice == "1":
            print("\n===== ALL BOOKS =====")
            library.display_books()

        elif choice == "2":
            print("\n===== ALL MEMBERS =====")
            library.display_members()

        elif choice == "3":
            search_name = input("Enter title, author or category: ").strip()

            if search_name == "":
                print("Search field cannot be empty.")
            else:
                library.search_book(search_name)

        elif choice == "4":
            book_id = input("Enter Book ID: ").strip()
            member_id = input("Enter Member ID: ").strip()

            if book_id == "" or member_id == "":
                print("Book ID and Member ID are required.")
            else:
                library.issue_book(book_id, member_id)

        elif choice == "5":
            book_id = input("Enter Book ID: ").strip()
            member_id = input("Enter Member ID: ").strip()

            if book_id == "" or member_id == "":
                print("Book ID and Member ID are required.")
            else:
                library.return_book(book_id, member_id)

        elif choice == "6":
            library.view_overdue_books()

        elif choice == "7":
            print("\nThank you for using LIBRATRACK!")
            print("Your library data has been saved.")
            break

        elif choice == "8":
            print("\n===== ADD NEW BOOK =====")

            book_id = input("Enter Book ID: ").strip()
            title = input("Enter Book Title: ").strip()
            author = input("Enter Author Name: ").strip()
            category = input("Enter Category: ").strip()

            duplicate = False

            for book in library.books:
                if book.book_id.lower() == book_id.lower():
                    duplicate = True

            if book_id == "" or title == "" or author == "" or category == "":
                print("All fields are required!")
            elif "|" in book_id + title + author + category:
                print("The | character cannot be used in these fields.")
            elif duplicate:
                print("A book with this ID already exists!")
            else:
                new_book = Book(book_id, title, author, category)
                library.add_book(new_book)

        elif choice == "9":
            print("\n===== REGISTER NEW MEMBER =====")

            member_id = input("Enter Member ID: ").strip()
            name = input("Enter Member Name: ").strip()

            duplicate = False

            for member in library.members:
                if member.member_id.lower() == member_id.lower():
                    duplicate = True

            if member_id == "" or name == "":
                print("All fields are required!")
            elif "|" in member_id + name:
                print("The | character cannot be used in these fields.")
            elif duplicate:
                print("A member with this ID already exists!")
            else:
                new_member = Member(member_id, name)
                library.register_member(new_member)

        else:
            print("Invalid choice! Please enter a number from 1 to 9.")


# Run console menu only when main.py is executed directly

if __name__ == "__main__":
    run_console()