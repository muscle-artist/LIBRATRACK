
from flask import Flask, jsonify, render_template, request
from datetime import datetime
from main import create_library, Book, Member

# Create Flask application
app = Flask(__name__)

# Load our existing library
library = create_library()


# ==========================================
# CONVERT PYTHON DATA INTO JSON
# ==========================================

def book_to_dict(book):

    return {
        "book_id": book.book_id,
        "title": book.title,
        "author": book.author,
        "category": book.category,
        "is_available": book.is_available,
        "borrow_count": book.borrow_count,
        "issue_date": (
            book.issue_date.strftime("%d-%m-%Y")
            if book.issue_date else None
        ),
        "due_date": (
            book.due_date.strftime("%d-%m-%Y")
            if book.due_date else None
        ),
        "issued_to": book.issued_to
    }


def member_to_dict(member):

    return {
        "member_id": member.member_id,
        "name": member.name,
        "borrowed_books": member.borrowed_books,
        "total_borrowed": len(member.borrowed_books)
    }


# ==========================================
# WEBSITE ROUTES
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# API ROUTES
# ==========================================

@app.route("/api/status")
def status():

    return jsonify({
        "message": "LIBRATRACK backend connected!",
        "total_books": len(library.books),
        "total_members": len(library.members)
    })


@app.route("/api/books")
def get_books():

    books_data = []

    for book in library.books:
        books_data.append(book_to_dict(book))

    return jsonify(books_data)


@app.route("/api/members")
def get_members():

    members_data = []

    for member in library.members:
        members_data.append(member_to_dict(member))

    return jsonify(members_data)

@app.route("/api/members", methods=["POST"])
def add_member():
    data = request.get_json(silent=True) or {}

    member_id = data.get("member_id", "").strip()
    name = data.get("name", "").strip()

    if not member_id or not name:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    if "|" in member_id + name:
        return jsonify({
            "success": False,
            "message": "The | character is not allowed."
        }), 400

    for member in library.members:
        if member.member_id.lower() == member_id.lower():
            return jsonify({
                "success": False,
                "message": "A member with this ID already exists."
            }), 400

    new_member = Member(member_id, name)
    library.register_member(new_member)

    return jsonify({
        "success": True,
        "message": "Member registered successfully!"
    })

# ==========================================
# ISSUE A BOOK
# ==========================================

@app.route("/api/issue", methods=["POST"])
def issue_book_api():

    data = request.get_json(silent=True) or {}

    book_id = data.get("book_id", "").strip()
    member_id = data.get("member_id", "").strip()

    if not book_id or not member_id:
        return jsonify({
            "success": False,
            "message": "Please select both a book and a member."
        }), 400

    selected_book = None
    selected_member = None

    for book in library.books:
        if book.book_id.lower() == book_id.lower():
            selected_book = book

    for member in library.members:
        if member.member_id.lower() == member_id.lower():
            selected_member = member

    if selected_book is None:
        return jsonify({
            "success": False,
            "message": "Book not found."
        }), 404

    if selected_member is None:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if not selected_book.is_available:
        return jsonify({
            "success": False,
            "message": "This book is already borrowed."
        }), 400

    if len(selected_member.borrowed_books) >= 3:
        return jsonify({
            "success": False,
            "message": "Borrowing limit reached. Maximum 3 books."
        }), 400

    library.issue_book(book_id, member_id)

    return jsonify({
        "success": True,
        "message": "Book issued successfully!",
        "due_date": selected_book.due_date.strftime("%d-%m-%Y")
    })


# ==========================================
# RETURN A BOOK
# ==========================================

@app.route("/api/return", methods=["POST"])
def return_book_api():

    data = request.get_json(silent=True) or {}

    book_id = data.get("book_id", "").strip()
    member_id = data.get("member_id", "").strip()

    if not book_id or not member_id:
        return jsonify({
            "success": False,
            "message": "Please select both a book and a member."
        }), 400

    selected_book = None
    selected_member = None

    for book in library.books:
        if book.book_id.lower() == book_id.lower():
            selected_book = book

    for member in library.members:
        if member.member_id.lower() == member_id.lower():
            selected_member = member

    if selected_book is None:
        return jsonify({
            "success": False,
            "message": "Book not found."
        }), 404

    if selected_member is None:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if book_id.lower() not in [
        borrowed.lower() for borrowed in selected_member.borrowed_books
    ]:
        return jsonify({
            "success": False,
            "message": "This member has not borrowed this book."
        }), 400

    if selected_book.issued_to != selected_member.member_id:
        return jsonify({
            "success": False,
            "message": "This book was issued to another member."
        }), 400

    # Calculate fine before returning the book
    today = datetime.now().date()
    late_days = (today - selected_book.due_date.date()).days
    fine = max(0, late_days) * 5

    library.return_book(book_id, member_id)

    return jsonify({
        "success": True,
        "message": "Book returned successfully!",
        "late_days": max(0, late_days),
        "fine": fine
    })

# ==========================================
# OVERDUE BOOKS
# ==========================================

@app.route("/api/overdue")
def get_overdue_books():

    today = datetime.now().date()
    overdue_books = []

    for book in library.books:

        if not book.is_available and book.due_date is not None:

            due_date = book.due_date.date()

            if due_date < today:

                late_days = (today - due_date).days
                fine = late_days * 5

                member_name = "Unknown"

                for member in library.members:
                    if member.member_id == book.issued_to:
                        member_name = member.name
                        break

                overdue_books.append({
                    "book_id": book.book_id,
                    "title": book.title,
                    "author": book.author,
                    "member_id": book.issued_to,
                    "member_name": member_name,
                    "due_date": book.due_date.strftime("%d-%m-%Y"),
                    "late_days": late_days,
                    "fine": fine
                })

    return jsonify(overdue_books)

# ==========================================
# ADD A NEW BOOK
# ==========================================

@app.route("/api/books", methods=["POST"])
def add_book():

    data = request.get_json()

    # Get book details from the website

    book_id = data.get("book_id", "").strip()
    title = data.get("title", "").strip()
    author = data.get("author", "").strip()
    category = data.get("category", "").strip()

    # Check for empty fields

    if not book_id or not title or not author or not category:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    # Prevent incorrect text-file formatting

    if "|" in book_id + title + author + category:
        return jsonify({
            "success": False,
            "message": "The | character is not allowed."
        }), 400

    # Check for duplicate book IDs

    for book in library.books:

        if book.book_id.lower() == book_id.lower():

            return jsonify({
                "success": False,
                "message": "A book with this ID already exists."
            }), 400

    # Create and save the new book

    new_book = Book(book_id, title, author, category)

    library.add_book(new_book)

    return jsonify({
        "success": True,
        "message": "Book added successfully!"
    })

# ==========================================
# RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
