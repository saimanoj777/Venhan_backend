# library_cli.py
# --------------------------------
# LIBRARY MANAGEMENT SYSTEM (CLI VERSION)
# --------------------------------

from datetime import datetime, timedelta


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
            print(f"Book with ISBN {isbn} already exists. Updating quantity.")
            self.books[isbn].quantity += quantity
        else:
            self.books[isbn] = Book(title, author, isbn, genre, quantity)
        print(f"✅ Book '{title}' added/updated successfully.\n")

    def update_book(self, isbn, **kwargs):
        if isbn in self.books:
            self.books[isbn].update_details(**kwargs)
            print(f"✅ Book '{isbn}' updated successfully.\n")
        else:
            print("⚠️ Book not found.\n")

    def remove_book(self, isbn):
        if isbn in self.books:
            del self.books[isbn]
            print(f"🗑️ Book '{isbn}' removed successfully.\n")
        else:
            print("⚠️ Book not found.\n")

    # ----- Borrower Management -----
    def add_borrower(self, name, contact, membership_id):
        if membership_id in self.borrowers:
            print("⚠️ Borrower already exists.\n")
        else:
            self.borrowers[membership_id] = Borrower(name, contact, membership_id)
            print(f"✅ Borrower '{name}' added successfully.\n")

    def update_borrower(self, membership_id, **kwargs):
        if membership_id in self.borrowers:
            self.borrowers[membership_id].update_info(**kwargs)
            print(f"✅ Borrower '{membership_id}' updated successfully.\n")
        else:
            print("⚠️ Borrower not found.\n")

    def remove_borrower(self, membership_id):
        if membership_id in self.borrowers:
            del self.borrowers[membership_id]
            print(f"🗑️ Borrower '{membership_id}' removed successfully.\n")
        else:
            print("⚠️ Borrower not found.\n")

    # ----- Borrow / Return -----
    def borrow_book(self, membership_id, isbn, days=14):
        if membership_id not in self.borrowers:
            print("⚠️ Invalid borrower ID.\n")
            return
        if isbn not in self.books:
            print("⚠️ Book not found.\n")
            return

        book = self.books[isbn]
        borrower = self.borrowers[membership_id]

        if book.quantity <= 0:
            print(f"❌ '{book.title}' is currently unavailable.\n")
            return

        due_date = datetime.now() + timedelta(days=days)
        borrower.borrowed_books[isbn] = due_date
        book.quantity -= 1

        print(f"📘 {borrower.name} borrowed '{book.title}'. Due on {due_date.date()}\n")

    def return_book(self, membership_id, isbn):
        if membership_id not in self.borrowers:
            print("⚠️ Invalid borrower ID.\n")
            return
        borrower = self.borrowers[membership_id]

        if isbn not in borrower.borrowed_books:
            print("⚠️ This borrower did not borrow this book.\n")
            return

        due_date = borrower.borrowed_books.pop(isbn)
        self.books[isbn].quantity += 1

        if datetime.now() > due_date:
            print(f"⚠️ Book returned late! Due date was {due_date.date()}.\n")
        else:
            print("✅ Book returned successfully.\n")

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

        if not results:
            print("🔍 No books found matching your search.\n")
        else:
            print("\n📚 Search Results:")
            for b in results:
                print(b)
            print()


# ---------- CLI Menu ----------
def main():
    lib = Library()

    while True:
        print("=" * 50)
        print("📖  LIBRARY MANAGEMENT SYSTEM")
        print("=" * 50)
        print("1. Add Book")
        print("2. Update Book")
        print("3. Remove Book")
        print("4. Add Borrower")
        print("5. Update Borrower")
        print("6. Remove Borrower")
        print("7. Borrow Book")
        print("8. Return Book")
        print("9. Search Book")
        print("10. Exit")
        print("=" * 50)

        choice = input("Enter your choice (1-10): ")

        if choice == "1":
            title = input("Enter title: ")
            author = input("Enter author: ")
            isbn = input("Enter ISBN: ")
            genre = input("Enter genre: ")
            quantity = int(input("Enter quantity: "))
            lib.add_book(title, author, isbn, genre, quantity)

        elif choice == "2":
            isbn = input("Enter ISBN of book to update: ")
            new_title = input("New title (leave blank to skip): ")
            new_author = input("New author (leave blank to skip): ")
            new_genre = input("New genre (leave blank to skip): ")
            new_quantity = input("New quantity (leave blank to skip): ")
            lib.update_book(
                isbn,
                title=new_title or None,
                author=new_author or None,
                genre=new_genre or None,
                quantity=int(new_quantity) if new_quantity else None,
            )

        elif choice == "3":
            isbn = input("Enter ISBN to remove: ")
            lib.remove_book(isbn)

        elif choice == "4":
            name = input("Enter borrower name: ")
            contact = input("Enter contact: ")
            member_id = input("Enter membership ID: ")
            lib.add_borrower(name, contact, member_id)

        elif choice == "5":
            member_id = input("Enter membership ID: ")
            new_name = input("New name (leave blank to skip): ")
            new_contact = input("New contact (leave blank to skip): ")
            lib.update_borrower(member_id, name=new_name or None, contact=new_contact or None)

        elif choice == "6":
            member_id = input("Enter membership ID to remove: ")
            lib.remove_borrower(member_id)

        elif choice == "7":
            member_id = input("Enter membership ID: ")
            isbn = input("Enter ISBN of book to borrow: ")
            days = input("Enter number of days (default 14): ")
            lib.borrow_book(member_id, isbn, days=int(days) if days else 14)

        elif choice == "8":
            member_id = input("Enter membership ID: ")
            isbn = input("Enter ISBN of book to return: ")
            lib.return_book(member_id, isbn)

        elif choice == "9":
            title = input("Search by title (leave blank if not): ")
            author = input("Search by author (leave blank if not): ")
            genre = input("Search by genre (leave blank if not): ")
            lib.search_books(title=title or None, author=author or None, genre=genre or None)

        elif choice == "10":
            print("👋 Exiting... Have a great day!")
            break

        else:
            print("⚠️ Invalid choice. Try again.\n")


# Run Program
if __name__ == "__main__":
    main()
