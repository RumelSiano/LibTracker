"""Dashboard Controller — PyMySQL."""
from .base_controller import BaseController
from models.book_model import Book, Borrowing, ActivityLog
from models.member_model import Member


class DashboardController(BaseController):
    def get_total_books_count(self):
        return Book.count()

    def get_active_loans_count(self):
        return Borrowing.count_active()

    def get_total_members_count(self):
        return Member.count()

    def get_overdue_books_count(self):
        return Borrowing.count_overdue()

    def get_books_trend(self):
        c = Book.count_recent(7)
        return f"+{c}" if c else "0"

    def get_loans_trend(self):
        c = Borrowing.count_recent(7)
        return f"+{c}" if c else "0"

    def get_members_trend(self):
        c = Member.count_recent(7)
        return f"+{c}" if c else "0"

    def get_overdue_trend(self):
        c = Borrowing.count_overdue_recent(7)
        return f"+{c}" if c else "0"

    def get_recent_activities(self):
        rows = ActivityLog.get_recent(7, 15)
        return [{'item': r.get('details') or r.get('action_type') or 'Activity',
                 'user': r.get('user_id') or r.get('member_id') or 'System',
                 'status': r.get('action_type') or 'Unknown'} for r in rows]

    def get_alert_data(self):
        alerts = []
        od = self.get_overdue_books_count()
        if od:
            alerts.append(("!", f"{od} overdue books"))
        ds = Borrowing.count_due_within(3)
        if ds:
            alerts.append(("", f"{ds} books due within 3 days"))
        # Low stock / out of stock — inline queries
        lo = Book.count_low_stock()
        out = Book.count_out_of_stock()
        if lo:
            alerts.append(("", f"{lo} books low stock"))
        if out:
            alerts.append(("", f"{out} books out of stock"))
        return alerts

    def get_loans_by_weekday(self):
        return Borrowing.weekday_stats(30)

    def get_monthly_acquisition_data(self):
        return Book.monthly_acquisitions(180)

    def get_genre_distribution(self):
        return Book.genre_distribution(8)

    def get_category_stats_data(self):
        return Book.category_stats(6)
