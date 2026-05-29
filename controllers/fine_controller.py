"""Fine Controller — PyMySQL."""
from datetime import datetime
from .base_controller import BaseController
from models.fine_model import Fine
from config.settings import FINE_PER_DAY, FINE_GRACE_PERIOD, MAX_FINE_PER_BOOK


class FineController(BaseController):
    def calculate_overdue_fine(self, days_overdue):
        if days_overdue <= FINE_GRACE_PERIOD:
            return 0
        return min((days_overdue - FINE_GRACE_PERIOD) * FINE_PER_DAY,
                   MAX_FINE_PER_BOOK)

    def can_member_borrow(self, member_id):
        return Fine.count_pending(member_id) == 0

    def create_fine(self, member_id, amount, fine_type='overdue',
                    borrowing_id=None, days_overdue=0, reason=None):
        return Fine.create(member_id, amount, fine_type, borrowing_id,
                           days_overdue, reason)

    def update_fine(self, fine_id, amount, fine_type=None, days_overdue=0, reason=None):
        return Fine.update(fine_id, amount, fine_type, days_overdue, reason)

    def create_overdue_fine(self, member_id, borrowing_id, days_overdue, book_title):
        amount = self.calculate_overdue_fine(days_overdue)
        if amount <= 0:
            return None
        return self.create_fine(member_id, amount, 'overdue', borrowing_id,
                                days_overdue, f'Overdue return: {book_title}')

    def get_member_fines(self, member_id):
        return Fine.get_by_member(member_id)

    def get_member_fines_by_status(self, member_id, status):
        return Fine.get_by_member_and_status(member_id, status)

    def get_all_fines(self):
        return Fine.get_all()

    def get_all_fines_by_status(self, status):
        rows = Fine.get_all()
        if status is None:
            return rows
        return [r for r in rows if r.get('status') == status]

    def pay_fine(self, fine_id, amount, payment_method='cash'):
        Fine.pay(fine_id, amount, payment_method)
        return True

    def waive_fine(self, fine_id, waived_by, reason):
        Fine.waive(fine_id, waived_by, reason)
        return True

    def get_member_total_outstanding(self, member_id):
        rows = Fine.get_by_member_and_status(member_id, 'pending')
        return sum(float(r.get('amount', 0)) for r in rows)

    def get_fine_statistics(self):
        rows = Fine.get_all()
        pending = [r for r in rows if r.get('status') == 'pending']
        paid = [r for r in rows if r.get('status') == 'paid']
        waived = [r for r in rows if r.get('status') == 'waived']
        return {
            'pending_count': len(pending),
            'paid_count': len(paid),
            'waived_count': len(waived),
            'total_pending': sum(float(r.get('amount', 0)) for r in pending),
            'total_collected': sum(float(r.get('paid_amount', 0)) for r in paid),
        }

    def delete_fine(self, fine_id):
        Fine.delete(fine_id)
        return True
