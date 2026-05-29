"""User — raw PyMySQL data access.

All methods are @staticmethod returning dicts (via DictCursor).
Password hashing is handled by controllers (utils/security.py).
"""

from datetime import datetime
from config.database import get_mysql_connection


class User:
    @staticmethod
    def get_by_credentials(username):
        """Find an active user by username or email."""
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM users "
                    "WHERE (username = %s OR email = %s) AND active = 1",
                    (username, username))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def get_by_id(user_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM users WHERE id = %s AND active = 1",
                    (user_id,))
                return cur.fetchone()
        finally:
            conn.close()

    @staticmethod
    def create(user_id, username, password_hash, name, role='staff', email=None):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users
                        (id, username, password, name, email, role, active, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, 1, %s)
                """, (user_id, username, password_hash, name, email, role,
                      datetime.utcnow()))
                conn.commit()
                return user_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update_last_login(user_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE users SET last_login = %s WHERE id = %s",
                    (datetime.utcnow(), user_id))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def get_all():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users ORDER BY created_at DESC")
                return cur.fetchall()
        finally:
            conn.close()

    @staticmethod
    def update(user_id, username, name, email, role, active=True):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users
                    SET username=%s, name=%s, email=%s, role=%s, active=%s
                    WHERE id=%s
                """, (username, name, email, role, active, user_id))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update_password(user_id, password_hash):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE users SET password = %s WHERE id = %s",
                    (password_hash, user_id))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def delete(user_id):
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def check_exists():
        conn = get_mysql_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS cnt FROM users")
                return cur.fetchone()['cnt'] > 0
        finally:
            conn.close()
