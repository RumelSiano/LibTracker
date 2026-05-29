"""Report Controller — PyMySQL."""
from datetime import date
from .base_controller import BaseController
from models.book_model import Book, Borrowing, ActivityLog
from models.member_model import Member


class ReportController(BaseController):
    # ── Overview KPIs ─────────────────────────────────────────

    def get_overview_kpis(self):
        books = Book.get_all()
        total_books = len(books)
        total_copies = sum(b.get('copies', 0) for b in books)
        available_copies = sum(b.get('available_copies', 0) for b in books)
        members = Member.get_all()
        total_members = len(members)
        active_members = sum(1 for m in members if m.get('status') == 'Active')
        active_loans = Borrowing.count_active()
        overdue_count = Borrowing.count_overdue()
        return {
            'total_books': total_books,
            'total_copies': total_copies,
            'available_copies': available_copies,
            'on_loan_copies': total_copies - available_copies,
            'total_members': total_members,
            'active_members': active_members,
            'active_loans': active_loans,
            'overdue_count': overdue_count,
        }

    # ── Distribution methods ──────────────────────────────────

    def get_category_distribution(self):
        return Book.count_by_category()

    def get_author_distribution(self, limit=10):
        return Book.count_by_author(limit)

    def get_borrowing_status_breakdown(self):
        return Borrowing.status_breakdown()

    def get_borrowing_trend(self, days=30):
        return Borrowing.trend(days)

    def get_borrowing_trend_range(self, start_date, end_date):
        return Borrowing.trend_range(start_date, end_date)

    def get_borrowing_activity(self, start_date, end_date, limit=500):
        return Borrowing.get_by_date_range(start_date, end_date, limit)

    def get_overdue_registry(self):
        return Borrowing.get_overdue_with_details()

    def get_inventory_stock_report(self):
        return Book.get_all()

    def get_top_books_bar(self, limit=10):
        return Borrowing.top_books(limit)

    def get_top_books_bar_range(self, start_date, end_date, limit=10):
        return Borrowing.top_books_range(start_date, end_date, limit)

    def get_member_activity(self, limit=50):
        # Not frequently used; return empty for now
        return []

    # ── Audit helpers ─────────────────────────────────────────

    def get_staff_activity_log(self, start_date=None, end_date=None, limit=200):
        action_types = ['AddBook', 'EditBook', 'DeleteBook', 'AddMember', 'EditMember',
                        'DeleteMember', 'AddUser', 'EditUser', 'DeleteUser']
        if start_date and end_date:
            return ActivityLog.get_by_action_types_and_dates(action_types, start_date, end_date, limit)
        else:
            return ActivityLog.get_by_action_types(action_types, limit)

    def get_circulation_audit_log(self, start_date=None, end_date=None, limit=200):
        action_types = ['BorrowBook', 'ReturnBook']
        if start_date and end_date:
            return ActivityLog.get_by_action_types_and_dates(action_types, start_date, end_date, limit)
        else:
            return ActivityLog.get_by_action_types(action_types, limit)

    def get_auth_sessions(self, start_date=None, end_date=None, limit=200):
        action_types = ['Login', 'Logout']
        if start_date and end_date:
            return ActivityLog.get_by_action_types_and_dates(action_types, start_date, end_date, limit)
        else:
            return ActivityLog.get_by_action_types(action_types, limit)

    def get_audit_action_counts(self, start_date=None, end_date=None):
        if start_date and end_date:
            rows = ActivityLog.get_by_action_types_and_dates(
                ['AddBook', 'EditBook', 'DeleteBook', 'AddMember', 'EditMember',
                 'DeleteMember', 'AddUser', 'EditUser', 'DeleteUser',
                 'BorrowBook', 'ReturnBook', 'Login', 'Logout'],
                start_date, end_date, 500)
        else:
            rows = ActivityLog.get_by_action_types(
                ['AddBook', 'EditBook', 'DeleteBook', 'AddMember', 'EditMember',
                 'DeleteMember', 'AddUser', 'EditUser', 'DeleteUser',
                 'BorrowBook', 'ReturnBook', 'Login', 'Logout'], 500)
        counts = {}
        for r in rows:
            t = r['action_type'] or 'Unknown'
            counts[t] = counts.get(t, 0) + 1
        return counts

    # ── Composite methods for Reports view ───────────────────

    def get_overview_charts(self):
        kpis = self.get_overview_kpis()
        return {
            'category': self.get_category_distribution(),
            'status': self.get_borrowing_status_breakdown(),
            'availability': {
                'Available': kpis['available_copies'],
                'On loan': kpis['on_loan_copies'],
            },
            'trend': self.get_borrowing_trend(30),
        }

    def get_circulation_data(self, start_date, end_date):
        activity_raw = self.get_borrowing_activity(start_date, end_date)
        overdue_raw = self.get_overdue_registry()

        # Serialize borrowing activity to dicts
        activity = []
        for r in activity_raw:
            activity.append({
                'borrow_date': str(r.get('borrow_date', '')),
                'book_title': r.get('book_title', ''),
                'borrower_name': r.get('borrower_name', ''),
                'member_id': r.get('member_id', ''),
                'due_date': str(r.get('due_date', '')),
                'return_date': str(r.get('return_date', '')),
                'status': r.get('status', ''),
            })

        # Serialize overdue to dicts
        overdue = []
        for r in overdue_raw:
            overdue.append({
                'book_title': r.get('book_title', ''),
                'member_name': r.get('member_name', ''),
                'email': r.get('email', ''),
                'phone': r.get('phone', ''),
                'due_date': str(r.get('due_date', '')),
                'days_overdue': max(r.get('days_overdue', 0), 0),
                'status': r.get('status', ''),
            })

        # Efficiency stats
        on_time = sum(1 for r in activity_raw
                      if r.get('return_date') and r.get('due_date')
                      and r['return_date'] <= r['due_date'])
        late = sum(1 for r in activity_raw
                   if r.get('return_date') and r.get('due_date')
                   and r['return_date'] > r['due_date'])
        still_borrowed = sum(1 for r in activity_raw if not r.get('return_date'))
        efficiency = {
            'On time': on_time,
            'Late return': late,
            'Still borrowed': still_borrowed,
        }

        # By category
        by_category = {}
        for r in activity_raw:
            cat = r.get('book_category', 'Unknown')
            by_category[cat] = by_category.get(cat, 0) + 1

        return {
            'efficiency': efficiency,
            'overdue': overdue,
            'trend': self.get_borrowing_trend_range(start_date, end_date),
            'by_category': by_category,
            'top_books': self.get_top_books_bar_range(start_date, end_date),
            'activity': activity,
        }

    def get_audit_data(self, start_date, end_date, include_staff=True):
        staff_raw = self.get_staff_activity_log(start_date, end_date) if include_staff else []
        circ_raw = self.get_circulation_audit_log(start_date, end_date)
        auth_raw = self.get_auth_sessions(start_date, end_date)

        def _serialise(rows):
            out = []
            for r in rows:
                out.append({
                    'timestamp': str(r.get('timestamp', '')),
                    'actor_name': r.get('member_id') or r.get('user_id') or 'System',
                    'action_type': r.get('action_type', ''),
                    'details': r.get('details', ''),
                })
            return out

        return {
            'action_counts': self.get_audit_action_counts(start_date, end_date),
            'staff': _serialise(staff_raw),
            'circulation': _serialise(circ_raw),
            'auth': _serialise(auth_raw),
        }

    def get_inventory_data(self):
        stock_raw = self.get_inventory_stock_report()
        stock = []
        for b in stock_raw:
            on_loan = (b.get('copies', 0) or 0) - (b.get('available_copies', 0) or 0)
            stock.append({
                'title': b.get('title', ''),
                'author': b.get('author', ''),
                'category': b.get('category', ''),
                'copies': b.get('copies', 0) or 0,
                'available_copies': b.get('available_copies', 0) or 0,
                'on_loan': max(on_loan, 0),
                'purpose': b.get('purpose', 'Borrow'),
            })

        purpose = {}
        for s in stock:
            p = s['purpose']
            purpose[p] = purpose.get(p, 0) + 1

        avail_copies = sum(s['available_copies'] for s in stock)
        loan_copies = sum(s['on_loan'] for s in stock)
        availability = {'Available': avail_copies, 'On loan': loan_copies}

        backup = [
            {'table': t, 'configured': 'Manual',
             'row_count': len(stock_raw) if t == 'books' else 0}
            for t in ['books', 'members', 'borrowings', 'users', 'fines']
        ]

        return {
            'purpose': purpose,
            'availability': availability,
            'stock': stock,
            'backup': backup,
        }
