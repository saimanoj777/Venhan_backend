from datetime import datetime, timedelta
from flask import Flask, request, jsonify

app = Flask(__name__)

# ---------- Book Class ----------
class Book:
    def __init__(self, title, author, isbn, genre, quantity):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.genre = genre
        self.quantity = quantity

    def update_details(self, title=None, author=None, genre=None, quantity=None):
        if title:
            self.title = title
        if author:
            self.author = author
        if genre:
            self.genre = genre
        if quantity is not None:
            self.quantity = quantity

    def __str__(self):
        return f"{self.title} by {self.author} | Genre: {self.genre} | ISBN: {self.isbn} | Available: {self.quantity}"


# ---------- Borrower Class ----------
class Borrower:
    def __init__(self, name, contact, membership_id):
        self.name = name
        self.contact = contact
        self.membership_id = membership_id
        self.borrowed_books = {}  # {isbn: due_date}

    def update_info(self, name=None, contact=None):
        if name:
            self.name = name
        if contact:
            self.contact = contact

    def __str__(self):
        return f"{self.name} (ID: {self.membership_id}) | Contact: {self.contact}"


# ---------- Library Class ----------
class Library:
    def __init__(self):
        self.books = {}      # {isbn: Book object}
        self.borrowers = {}  # {membership_id: Borrower object}

    # ----- Book Management -----
    def add_book(self, title, author, isbn, genre, quantity):
        if isbn in self.books:
            self.books[isbn].quantity += quantity
        else:
            self.books[isbn] = Book(title, author, isbn, genre, quantity)

    def update_book(self, isbn, **kwargs):
        if isbn in self.books:
            self.books[isbn].update_details(**kwargs)

    def remove_book(self, isbn):
        if isbn in self.books:
            del self.books[isbn]

    # ----- Borrower Management -----
    def add_borrower(self, name, contact, membership_id):
        if membership_id in self.borrowers:
            return "Borrower already exists."
        else:
            self.borrowers[membership_id] = Borrower(name, contact, membership_id)

    def update_borrower(self, membership_id, **kwargs):
        if membership_id in self.borrowers:
            self.borrowers[membership_id].update_info(**kwargs)

    def remove_borrower(self, membership_id):
        if membership_id in self.borrowers:
            del self.borrowers[membership_id]

    # ----- Borrow / Return -----
    def borrow_book(self, membership_id, isbn, days=14):
        if membership_id not in self.borrowers:
            return "Invalid borrower ID."
        if isbn not in self.books:
            return "Book not found."
        book = self.books[isbn]
        borrower = self.borrowers[membership_id]
        if book.quantity <= 0:
            return f"'{book.title}' is currently unavailable."
        due_date = datetime.now() + timedelta(days=days)
        borrower.borrowed_books[isbn] = due_date
        book.quantity -= 1
        return f"{borrower.name} borrowed '{book.title}'. Due on {due_date.date()}"

    def return_book(self, membership_id, isbn):
        if membership_id not in self.borrowers:
            return "Invalid borrower ID."
        borrower = self.borrowers[membership_id]
        if isbn not in borrower.borrowed_books:
            return "This borrower did not borrow this book."
        due_date = borrower.borrowed_books.pop(isbn)
        self.books[isbn].quantity += 1
        if datetime.now() > due_date:
            return f"Book returned late! Due date was {due_date.date()}."
        else:
            return "Book returned successfully."

    # ----- Search -----
    def search_books(self, title=None, author=None, genre=None):
        results = []
        for book in self.books.values():
            if (
                (title and title.lower() in book.title.lower())
                or (author and author.lower() in book.author.lower())
                or (genre and genre.lower() in book.genre.lower())
            ):
                results.append(book)

        return results


# Initialize Library
library = Library()

# Routes for Flask API

@app.route('/add_book', methods=['POST'])
def add_book():
    data = request.json
    library.add_book(data['title'], data['author'], data['isbn'], data['genre'], data['quantity'])
    return jsonify(message="Book added successfully.")

@app.route('/update_book', methods=['POST'])
def update_book():
    data = request.json
    library.update_book(data['isbn'], title=data.get('title'), author=data.get('author'), genre=data.get('genre'), quantity=data.get('quantity'))
    return jsonify(message="Book updated successfully.")

@app.route('/remove_book', methods=['POST'])
def remove_book():
    data = request.json
    library.remove_book(data['isbn'])
    return jsonify(message="Book removed successfully.")

@app.route('/borrow_book', methods=['POST'])
def borrow_book():
    data = request.json
    result = library.borrow_book(data['membership_id'], data['isbn'], data.get('days', 14))
    return jsonify(message=result)

@app.route('/return_book', methods=['POST'])
def return_book():
    data = request.json
    result = library.return_book(data['membership_id'], data['isbn'])
    return jsonify(message=result)

@app.route('/search_books', methods=['GET'])
def search_books():
    title = request.args.get('title')
    author = request.args.get('author')
    genre = request.args.get('genre')
    results = library.search_books(title, author, genre)
    return jsonify(books=[str(book) for book in results])

@app.route('/')
def index():
    return jsonify(message="Welcome to the Library Management System!")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
