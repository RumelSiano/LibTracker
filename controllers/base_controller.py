"""Base Controller — PyMySQL connection management."""

from config.database import get_mysql_connection


class BaseController:
    """Provides get_connection(), error handling, and input validation.

    Subclasses call model methods for data access and add business logic
    (validation, audit logging, orchestration).  No SQL lives here.
    """

    def __init__(self):
        self.view = None

    def set_view(self, view):
        self.view = view
        return self

    # ── Database connection ─────────────────────────────────

    def get_connection(self):
        """Return a fresh PyMySQL connection (DictCursor).

        The caller **must** close the connection when done,
        typically via a try/finally block.
        """
        return get_mysql_connection()

    # ── Convenience helpers ─────────────────────────────────

    def execute_query(self, sql, params=None):
        """Run a SELECT and return all rows as a list of dicts."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall()
        finally:
            conn.close()

    def execute_one(self, sql, params=None):
        """Run a SELECT and return the first row as a dict, or None."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone()
        finally:
            conn.close()

    def execute_update(self, sql, params=None):
        """Run an INSERT / UPDATE / DELETE and return the affected row count."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                n = cursor.execute(sql, params)
                conn.commit()
                return n
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def execute_insert(self, sql, params=None):
        """Run an INSERT and return the lastrowid (auto-increment pk)."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                conn.commit()
                return cursor.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ── Error / validation (unchanged) ──────────────────────

    def handle_error(self, error, msg="An error occurred"):
        print(f"Controller Error: {error}")
        if self.view and hasattr(self.view, 'show_error'):
            self.view.show_error(msg)
        return False

    def validate_input(self, data, required):
        for f in required:
            if f not in data or not data[f]:
                return False, f"{f} is required"
        return True, None
