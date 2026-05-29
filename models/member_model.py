"""Member — raw PyMySQL data access.

All methods are @staticmethod returning dicts (via DictCursor).
"""

from datetime import datetime
from config.database import get_mysql_connection


class Member:
    @staticmethod
    def get_all():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM members ORDER BY id DESC")
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_id(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM members WHERE id = %s", (member_id,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def search(search_term):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                pattern = f"%{search_term}%"
                cur.execute(
                    "SELECT * FROM members "
                    "WHERE name LIKE %s OR email LIKE %s OR id LIKE %s "
                    "ORDER BY id DESC",
                    (pattern, pattern, pattern))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def find_by_name(name):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                pattern = f"%{name}%"
                cur.execute(
                    "SELECT * FROM members WHERE name LIKE %s LIMIT 1",
                    (pattern,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def count():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS cnt FROM members")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_active():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM members WHERE status = 'Active'")
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def count_recent(days=7):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM members "
                    "WHERE joined_date >= DATE_SUB(NOW(), INTERVAL %s DAY)",
                    (days,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def create(member_id, name, email='', phone='', address='',
               membership_type='Standard', status='Active'):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO members
                        (id, name, email, phone, address,
                         membership_type, status, joined_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (member_id, name, email, phone, address,
                      membership_type, status, datetime.utcnow().date()))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def create_guest(name):
        """Create a guest member with an auto-generated ID."""
        from services.id_service import IDService
        member_id = IDService.generate_id('member')
        Member.create(member_id, name, membership_type='Guest')
        return member_id

    @staticmethod
    def update(member_id, name, email='', phone='', address='',
               membership_type='Standard', status='Active'):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE members
                    SET name=%s, email=%s, phone=%s, address=%s,
                        membership_type=%s, status=%s
                    WHERE id=%s
                """, (name, email, phone, address,
                      membership_type, status, member_id))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def delete(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM members WHERE id = %s", (member_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def deactivate(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE members SET status = 'Inactive' WHERE id = %s",
                    (member_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def get_borrowing_history(member_id):
        """Get all borrowings for a member with book info."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT b.*, bk.title, bk.author
                    FROM borrowings b
                    JOIN books bk ON b.book_id = bk.id
                    WHERE b.member_id = %s
                    ORDER BY b.borrow_date DESC
                """, (member_id,))
                return cur.fetchall()
        finally:
            conn.close()
