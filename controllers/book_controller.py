"""Book Controller — PyMySQL.

Organised into four sections:
  • Query Methods   — read-only lookups and search
  • Book CRUD       — add / update / delete books
  • Category CRUD   — manage the categories table
  • Borrowing Ops   — record borrowing, return, and borrowing queries
"""

from datetime import datetime

from .base_controller import BaseController
from models.book_model import Book, Borrowing, Category
from services.audit_service import AuditService


class BookController(BaseController):
    """Business-logic layer for books, categories, and borrowing."""

    # ── Query Methods ─────────────────────────────────────────

    def get_all_books(self):
        return Book.get_all()

    def get_book_by_id(self, book_id):
        return Book.get_by_id(book_id)

    def search_books(self, search_term=None, category=None, limit=50):
        if search_term and category and category != "All Categories":
            return Book.search_by_term_and_category(search_term, category, limit)
        elif search_term:
            return Book.search_by_term(search_term, limit)
        elif category and category != "All Categories":
            return Book.search_by_category(category, limit)
        else:
            return Book.search_all(limit)

    def get_categories(self):
        return Book.get_categories()

    def get_available_books(self):
        return Book.get_available()

    # ── Book CRUD ─────────────────────────────────────────────

    def add_book(self, book_data):
        title = book_data.get('title', '')
        author = book_data.get('author', '')
        isbn = book_data.get('isbn', '')
        category = book_data.get('category', 'Uncategorized')
        publisher = book_data.get('publisher') or ''
        pub_year = book_data.get('publication_year') or 0
        copies = book_data.get('copies') or 1
        avail = book_data.get('available_copies') or copies
        purpose = book_data.get('purpose', 'Borrow')
        desc = book_data.get('description') or ''

        book_id = Book.create(title, author, isbn, category, publisher,
                              pub_year, copies, avail, purpose, desc)
        AuditService.book_added(title, author, isbn)
        return book_id

    def update_book(self, book_id, book_data):
        title = book_data.get('title', '')
        author = book_data.get('author', '')
        isbn = book_data.get('isbn', '')
        category = book_data.get('category', '')
        publisher = book_data.get('publisher') or ''
        pub_year = book_data.get('publication_year') or 0
        copies = book_data.get('copies') or 1
        purpose = book_data.get('purpose', 'Borrow')
        desc = book_data.get('description') or ''

        ok = Book.update(book_id, title, author, isbn, category, publisher,
                         pub_year, copies, purpose, desc)
        if ok:
            AuditService.book_updated(book_id, title, author)
        return ok

    def delete_book(self, book_id):
        b = Book.get_by_id(book_id)
        if not b:
            return False
        ok = Book.delete(book_id)
        if ok:
            AuditService.book_deleted(book_id, b['title'], b['author'])
        return ok

    # ── Category CRUD ─────────────────────────────────────────

    def get_all_categories(self):
        return Category.get_all()

    def add_category(self, name, description=None):
        return Category.create(name, description)

    def update_category(self, category_id, name, description=None):
        Category.update(category_id, name, description)

    def delete_category(self, category_id):
        Category.delete(category_id)

    # ── Borrowing Operations ──────────────────────────────────

    def record_borrowing(self, book_id, member_id, due_date, notes=""):
        if not book_id or not member_id or not due_date:
            return False

        b = Book.get_by_id(book_id)
        if not b or b.get('available_copies', 0) <= 0:
            return False

        Book.decrement_available(book_id)
        borrow_date = datetime.utcnow().strftime('%Y-%m-%d')
        Borrowing.create(book_id, member_id, due_date, borrow_date)
        AuditService.book_borrowed(book_id, member_id)
        return True

    def return_book(self, borrowing_id):
        if not borrowing_id:
            return False

        # Get borrowing to find book_id
        conn = self.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM borrowings WHERE id = %s", (borrowing_id,))
                br = cur.fetchone()
        finally:
            conn.close()

        if not br:
            return False

        Borrowing.return_book(borrowing_id)
        Book.increment_available(br['book_id'])
        AuditService.book_returned(br['book_id'], br['member_id'])
        return True

    # ── Borrowing Queries ─────────────────────────────────────

    def get_all_borrowings(self, limit=100):
        return Borrowing.get_all(limit)

    def get_active_borrowings(self):
        return Borrowing.get_active()

    def get_overdue_borrowings(self):
        return Borrowing.get_overdue()

    def get_borrowing_history(self, limit=500):
        return Borrowing.get_history(limit)
