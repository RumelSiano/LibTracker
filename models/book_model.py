"""Book, Borrowing, Category, ActivityLog — raw PyMySQL data access.

All methods are @staticmethod returning dicts (via DictCursor).
No SQLAlchemy dependency.  Callers must handle their own connections.
"""

from datetime import datetime
from config.database import get_mysql_connection


# ═══════════════════════════════════════════════════════════════
#  Book
# ═══════════════════════════════════════════════════════════════

class Book:
    @staticmethod
    def get_all():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM books ORDER BY title")
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_id(book_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM books WHERE id = %s", (book_id,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def search_all(limit=50):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM books ORDER BY title LIMIT %s", (limit,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def search_by_term(term, limit=50):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                pattern = f"%{term}%"
                cur.execute(
                    "SELECT * FROM books "
                    "WHERE (title LIKE %s OR author LIKE %s OR isbn LIKE %s) "
                    "ORDER BY title LIMIT %s",
                    (pattern, pattern, pattern, limit))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def search_by_category(category, limit=50):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM books WHERE category = %s "
                    "ORDER BY title LIMIT %s",
                    (category, limit))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def search_by_term_and_category(term, category, limit=50):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                pattern = f"%{term}%"
                cur.execute(
                    "SELECT * FROM books "
                    "WHERE (title LIKE %s OR author LIKE %s OR isbn LIKE %s) "
                    "AND category = %s "
                    "ORDER BY title LIMIT %s",
                    (pattern, pattern, pattern, category, limit))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_categories():
        """Return distinct category names from the books table."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT DISTINCT category FROM books ORDER BY category")
                return [r['category'] for r in cur.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def get_available():
        return Book.get_all()

    @staticmethod
    def count():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS cnt FROM books")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def create(title, author, isbn, category, publisher='', publication_year=0,
               copies=1, available_copies=1, purpose='Borrow', description=''):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO books (title, author, isbn, category, publisher,
                                       publication_year, copies, available_copies,
                                       purpose, description, created_at)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (title, author, isbn, category, publisher,
                      publication_year, copies, available_copies,
                      purpose, description, datetime.utcnow()))
                conn.commit()
                return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update(book_id, title, author, isbn, category, publisher='',
               publication_year=0, copies=1, purpose='Borrow', description=''):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE books
                    SET title=%s, author=%s, isbn=%s, category=%s, publisher=%s,
                        publication_year=%s, copies=%s, purpose=%s, description=%s
                    WHERE id=%s
                """, (title, author, isbn, category, publisher,
                      publication_year, copies, purpose, description, book_id))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def delete(book_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM books WHERE id = %s", (book_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def decrement_available(book_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE books SET available_copies = available_copies - 1 "
                    "WHERE id = %s AND available_copies > 0", (book_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def increment_available(book_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE books SET available_copies = available_copies + 1 "
                    "WHERE id = %s", (book_id,))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ── Aggregation helpers for dashboard / reports ──────────

    @staticmethod
    def count_by_category():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(category, 'Uncategorized') AS label,
                           COUNT(*) AS cnt
                    FROM books
                    GROUP BY category
                    ORDER BY cnt DESC
                """)
                return {r['label']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def count_by_author(limit=10):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(author, 'Unknown') AS label,
                           COUNT(*) AS cnt
                    FROM books
                    GROUP BY author
                    ORDER BY cnt DESC
                    LIMIT %s
                """, (limit,))
                return {r['label']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def genre_distribution(limit=8):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(category, 'Uncategorized') AS label,
                           COUNT(*) AS cnt
                    FROM books
                    GROUP BY category
                    ORDER BY cnt DESC
                    LIMIT %s
                """, (limit,))
                return {r['label']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def category_stats(limit=6):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(category, 'Uncategorized') AS label,
                           COUNT(*) AS cnt
                    FROM books
                    GROUP BY category
                    ORDER BY cnt DESC
                    LIMIT %s
                """, (limit,))
                rows = cur.fetchall()
            total = Book.count()
            colors = ["#4299E1", "#48BB78", "#ED8936", "#A0AEC0", "#9F7AEA", "#F56565"]
            return [(r['label'], int((r['cnt'] / total) * 100) if total else 0,
                     colors[i % 6]) for i, r in enumerate(rows)]
        finally:
            conn.close()

    @staticmethod
    def monthly_acquisitions(days=180):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DATE_FORMAT(created_at, '%%Y-%%m') AS month,
                           COUNT(*) AS cnt
                    FROM books
                    WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
                    GROUP BY month
                    ORDER BY month
                """, (days,))
                return {r['month']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def count_recent(days=7):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) AS cnt FROM books
                    WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
                """, (days,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_low_stock():
        """Books with 1–2 available copies."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM books "
                    "WHERE available_copies > 0 AND available_copies <= 2")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_out_of_stock():
        """Books with 0 available copies."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM books "
                    "WHERE available_copies = 0")
                return cur.fetchone()['cnt']
        finally:
            conn.close()


# ═══════════════════════════════════════════════════════════════
#  Category
# ═══════════════════════════════════════════════════════════════

class Category:
    @staticmethod
    def get_all():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM categories ORDER BY name")
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def create(name, description=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO categories (name, description, created_at) "
                    "VALUES (%s, %s, %s)",
                    (name.strip(), description, datetime.utcnow()))
                conn.commit()
                return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update(category_id, name, description=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE categories SET name=%s, description=%s WHERE id=%s",
                    (name.strip(), description, category_id))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def delete(category_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM categories WHERE id = %s", (category_id,))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


# ═══════════════════════════════════════════════════════════════
#  Borrowing
# ═══════════════════════════════════════════════════════════════

class Borrowing:
    @staticmethod
    def get_all(limit=100):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM borrowings ORDER BY borrow_date DESC LIMIT %s",
                    (limit,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_active():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT * FROM borrowings
                    WHERE status IN ('Borrowed', 'Overdue')
                    ORDER BY due_date ASC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_overdue():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT * FROM borrowings
                    WHERE status = 'Overdue'
                    ORDER BY due_date ASC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_history(limit=500):
        """Returned borrowings with book title/author and member name."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT b.*, bk.title, bk.author,
                           m.name AS member_name
                    FROM borrowings b
                    JOIN books bk ON b.book_id = bk.id
                    LEFT JOIN members m ON b.member_id = m.id
                    WHERE b.status = 'Returned'
                    ORDER BY b.return_date DESC
                    LIMIT %s
                """, (limit,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_member(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM borrowings WHERE member_id = %s "
                    "ORDER BY borrow_date DESC", (member_id,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_date_range(start_date, end_date, limit=500):
        """Borrowings in date range with book title and member name."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT b.*, bk.title AS book_title, bk.author AS book_author,
                           bk.category AS book_category,
                           m.name AS borrower_name, m.email, m.phone
                    FROM borrowings b
                    JOIN books bk ON b.book_id = bk.id
                    LEFT JOIN members m ON b.member_id = m.id
                    WHERE b.borrow_date BETWEEN %s AND %s
                    ORDER BY b.borrow_date DESC
                    LIMIT %s
                """, (start_date, end_date, limit))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_overdue_with_details():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT b.*, bk.title AS book_title, bk.author AS book_author,
                           m.name AS member_name, m.email, m.phone,
                           DATEDIFF(CURDATE(), b.due_date) AS days_overdue
                    FROM borrowings b
                    JOIN books bk ON b.book_id = bk.id
                    LEFT JOIN members m ON b.member_id = m.id
                    WHERE (b.status = 'Overdue')
                       OR (b.status = 'Borrowed'
                           AND b.due_date < CURDATE()
                           AND b.return_date IS NULL)
                    ORDER BY days_overdue DESC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def create(book_id, member_id, due_date, borrow_date):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO borrowings
                        (book_id, member_id, borrow_date, due_date, status, created_at)
                    VALUES (%s, %s, %s, %s, 'Borrowed', %s)
                """, (book_id, member_id, borrow_date, due_date, datetime.utcnow()))
                conn.commit()
                return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def return_book(borrowing_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE borrowings
                    SET status = 'Returned', return_date = CURDATE()
                    WHERE id = %s
                """, (borrowing_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def count_active():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM borrowings "
                    "WHERE return_date IS NULL")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_overdue():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM borrowings "
                    "WHERE due_date < CURDATE() AND return_date IS NULL")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_recent(days=7):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM borrowings "
                    "WHERE borrow_date >= DATE_SUB(NOW(), INTERVAL %s DAY)",
                    (days,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_overdue_recent(days=7):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) AS cnt FROM borrowings
                    WHERE due_date >= DATE_SUB(NOW(), INTERVAL %s DAY)
                      AND due_date < NOW()
                      AND return_date IS NULL
                """, (days,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_due_within(days=3):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) AS cnt FROM borrowings
                    WHERE due_date BETWEEN CURDATE()
                                      AND DATE_ADD(CURDATE(), INTERVAL %s DAY)
                      AND return_date IS NULL
                """, (days,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def weekday_stats(days=30):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DAYNAME(borrow_date) AS w, COUNT(*) AS c
                    FROM borrowings
                    WHERE borrow_date >= DATE_SUB(NOW(), INTERVAL %s DAY)
                    GROUP BY w
                    ORDER BY DAYOFWEEK(borrow_date)
                """, (days,))
                rows = cur.fetchall()
            wd = {'Monday': 0, 'Tuesday': 0, 'Wednesday': 0,
                  'Thursday': 0, 'Friday': 0, 'Saturday': 0, 'Sunday': 0}
            for r in rows:
                wd[r['w']] = r['c']
            return wd
        finally:
            conn.close()

    @staticmethod
    def trend_range(start_date, end_date):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT borrow_date AS d, COUNT(*) AS c
                    FROM borrowings
                    WHERE borrow_date BETWEEN %s AND %s
                    GROUP BY borrow_date
                    ORDER BY borrow_date
                """, (start_date, end_date))
                return {str(r['d']): r['c'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def trend(days=30):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT borrow_date AS d, COUNT(*) AS c
                    FROM borrowings
                    WHERE borrow_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                    GROUP BY borrow_date
                    ORDER BY borrow_date
                """, (days,))
                return {str(r['d']): r['c'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def status_breakdown():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT status, COUNT(*) AS c
                    FROM borrowings
                    GROUP BY status
                """)
                return {r['status']: r['c'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def top_books(limit=10):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(bk.title, 'Unknown') AS label,
                           COUNT(br.id) AS cnt
                    FROM borrowings br
                    JOIN books bk ON br.book_id = bk.id
                    GROUP BY bk.id, bk.title
                    ORDER BY cnt DESC
                    LIMIT %s
                """, (limit,))
                return {r['label']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()

    @staticmethod
    def top_books_range(start_date, end_date, limit=10):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(bk.title, 'Unknown') AS label,
                           COUNT(br.id) AS cnt
                    FROM borrowings br
                    JOIN books bk ON br.book_id = bk.id
                    WHERE br.borrow_date BETWEEN %s AND %s
                    GROUP BY bk.id, bk.title
                    ORDER BY cnt DESC
                    LIMIT %s
                """, (start_date, end_date, limit))
                return {r['label']: r['cnt'] for r in cur.fetchall()}
        finally:
            conn.close()


# ═══════════════════════════════════════════════════════════════
#  ActivityLog
# ═══════════════════════════════════════════════════════════════

class ActivityLog:
    @staticmethod
    def get_recent(days=7, limit=15):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT *
                    FROM activity_log
                    WHERE timestamp >= DATE_SUB(NOW(), INTERVAL %s DAY)
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (days, limit))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_action_types(action_types, limit=200):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                placeholders = ','.join(['%s'] * len(action_types))
                sql = (f"SELECT * FROM activity_log "
                       f"WHERE action_type IN ({placeholders}) "
                       f"ORDER BY timestamp DESC LIMIT %s")
                params = list(action_types) + [limit]
                cur.execute(sql, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_action_types_and_dates(action_types, start_date, end_date, limit=200):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                placeholders = ','.join(['%s'] * len(action_types))
                sql = (f"SELECT * FROM activity_log "
                       f"WHERE action_type IN ({placeholders}) "
                       f"AND DATE(timestamp) BETWEEN %s AND %s "
                       f"ORDER BY timestamp DESC LIMIT %s")
                params = list(action_types) + [start_date, end_date, limit]
                cur.execute(sql, params)
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def create(action_type, details='', member_id=None, user_id=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO activity_log
                        (member_id, user_id, action_type, details, timestamp)
                    VALUES (%s, %s, %s, %s, %s)
                """, (member_id, user_id, action_type, details, datetime.utcnow()))
                conn.commit()
                return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
