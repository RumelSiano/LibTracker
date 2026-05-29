"""User Controller — PyMySQL."""
from .base_controller import BaseController
from models.auth_model import User
from services.id_service import IDService
from utils.security import hash_password


class UserController(BaseController):
    def get_all_users(self):
        return User.get_all()

    def add_user(self, username, name, email, role, password):
        uid = IDService.generate_id('user')
        User.create(uid, username, hash_password(password), name, role, email)
        return uid

    def update_user(self, user_id, username, name, email, role, active=True):
        u = User.get_by_id(user_id)
        if not u:
            return False
        User.update(user_id, username, name, email, role, active)
        return True

    def delete_user(self, user_id):
        return User.delete(user_id)

    def deactivate_user(self, user_id):
        u = User.get_by_id(user_id)
        if u:
            User.update(user_id, u['username'], u['name'], u['email'],
                        u['role'], False)
            return True
        return False

    def reset_user_password(self, user_id, new_password):
        u = User.get_by_id(user_id)
        if u:
            User.update_password(user_id, hash_password(new_password))
            return True
        return False

    def get_user_statistics(self):
        rows = User.get_all()
        total = sum(1 for r in rows if r.get('active'))
        admin = sum(1 for r in rows if r.get('role') == 'admin' and r.get('active'))
        staff = sum(1 for r in rows if r.get('role') in ('staff', 'librarian') and r.get('active'))
        return {'total': total, 'admin': admin, 'staff': staff}
