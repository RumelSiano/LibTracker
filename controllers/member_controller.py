"""Member Controller — PyMySQL."""
from .base_controller import BaseController
from models.member_model import Member
from services.id_service import IDService
from services.audit_service import AuditService


class MemberController(BaseController):
    """CRUD and query operations for library members."""

    # ── Query Methods ─────────────────────────────────────────

    def get_all_members(self):
        return Member.get_all()

    def search_members(self, search_term):
        return Member.search(search_term)

    def find_member_by_name(self, name):
        return Member.find_by_name(name)

    def get_member_history(self, member_id):
        return Member.get_borrowing_history(member_id)

    # ── CRUD Methods ─────────────────────────────────────────

    def add_member(self, member_id, name, email='', phone='', address='',
                   membership_type='Standard', status='Active'):
        Member.create(member_id, name, email, phone, address,
                      membership_type, status)
        AuditService.member_added(member_id, name)

    def create_guest_member(self, name):
        return Member.create_guest(name)

    def update_member(self, member_id, name, email='', phone='', address='',
                      membership_type='Standard', status='Active'):
        ok = Member.update(member_id, name, email, phone, address,
                           membership_type, status)
        if ok:
            AuditService.member_updated(member_id, name)
        return ok

    def delete_member(self, member_id):
        ok = Member.delete(member_id)
        if ok:
            AuditService.member_deleted(member_id)
        return ok

    def deactivate_member(self, member_id):
        return Member.deactivate(member_id)
