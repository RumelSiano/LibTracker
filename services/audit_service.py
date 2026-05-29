"""Audit Service — PyMySQL."""
from models.book_model import ActivityLog


class AuditService:
    @staticmethod
    def log(action_type, member_id=None, user_id=None, details=''):
        try:
            ActivityLog.create(action_type, details, member_id, user_id)
        except Exception as e:
            print(f"AuditService: {e}")

    @staticmethod
    def book_added(title, author, isbn):
        AuditService.log('AddBook', details=f"Added book: '{title}' by {author} (ISBN: {isbn})")

    @staticmethod
    def book_updated(book_id, title, author):
        AuditService.log('EditBook', details=f"Updated book ID: {book_id} - '{title}' by {author}")

    @staticmethod
    def book_deleted(book_id, title, author):
        AuditService.log('DeleteBook', details=f"Deleted book: '{title}' by {author} (ID: {book_id})")

    @staticmethod
    def book_borrowed(book_id, member_id):
        AuditService.log('BorrowBook', member_id=member_id, details=f"Borrowed book ID: {book_id}")

    @staticmethod
    def book_returned(book_id, member_id):
        AuditService.log('ReturnBook', member_id=member_id, details=f"Returned book ID: {book_id}")

    @staticmethod
    def member_added(member_id, name):
        AuditService.log('AddMember', member_id=member_id, details=f"Added member: {name} (ID: {member_id})")

    @staticmethod
    def member_updated(member_id, name):
        AuditService.log('EditMember', member_id=member_id, details=f"Updated member: {name} (ID: {member_id})")

    @staticmethod
    def member_deleted(member_id):
        AuditService.log('DeleteMember', member_id=member_id, details=f"Deleted member ID: {member_id}")

    @staticmethod
    def user_action(user_id, action_type, details=''):
        AuditService.log(action_type, user_id=user_id, details=details)
