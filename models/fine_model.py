"""Fine — raw PyMySQL data access.

All methods are @staticmethod returning dicts (via DictCursor).
"""

from datetime import datetime
from config.database import get_mysql_connection


class Fine:
   
    @staticmethod
    def get_all():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT f.*, 
                           m.name AS member_name, 
                           b.title AS book_title
                    FROM fines f
                    LEFT JOIN members m ON f.member_id = m.id
                    LEFT JOIN borrowings br ON f.borrowing_id = br.id
                    LEFT JOIN books b ON br.book_id = b.id
                    ORDER BY f.issued_date DESC
                """)
                return cur.fetchall()
        finally:
            conn.close()


    @staticmethod
    def get_by_member(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM fines WHERE member_id = %s "
                    "ORDER BY issued_date DESC", (member_id,))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def get_by_member_and_status(member_id, status):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM fines WHERE member_id = %s AND status = %s "
                    "ORDER BY issued_date DESC", (member_id, status))
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def count_pending(member_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM fines "
                    "WHERE member_id = %s AND status = 'pending'", (member_id,))
                return cur.fetchone()['cnt']
        finally:
            conn.close()

    @staticmethod
    def create(member_id, amount, fine_type='overdue', borrowing_id=None,
               days_overdue=0, reason=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO fines
                        (member_id, borrowing_id, fine_type, amount,
                         days_overdue, reason, status, issued_date, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, 'pending', %s, %s)
                """, (member_id, borrowing_id, fine_type, amount,
                      days_overdue, reason, datetime.utcnow(), datetime.utcnow()))
                conn.commit()
                return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update(fine_id, amount, fine_type='overdue', days_overdue=0, reason=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE fines
                    SET amount=%s, fine_type=%s, days_overdue=%s, reason=%s
                    WHERE id=%s
                """, (amount, fine_type, days_overdue, reason, fine_id))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def pay(fine_id, amount, payment_method='cash'):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE fines
                    SET status='paid', paid_date=%s, paid_amount=%s,
                        payment_method=%s
                    WHERE id=%s
                """, (datetime.utcnow(), amount, payment_method, fine_id))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def waive(fine_id, waived_by, reason):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE fines
                    SET status='waived', waived_by=%s, waived_reason=%s
                    WHERE id=%s
                """, (waived_by, reason, fine_id))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def delete(fine_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM fines WHERE id = %s", (fine_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
