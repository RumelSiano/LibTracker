"""Auth Controller — PyMySQL."""
from datetime import datetime
from .base_controller import BaseController
from models.auth_model import User
from services.id_service import IDService
from utils.security import hash_password, verify_password


class AuthController(BaseController):
    def __init__(self):
        super().__init__()
        self.current_user = None

    def login(self, username, password, role_required=None):
        if not username or not password:
            return None
        u = User.get_by_credentials(username)
        if not u or not verify_password(password, u['password']):
            return None
        if role_required and u['role'] != role_required.lower():
            return None
        User.update_last_login(u['id'])
        self.current_user = {
            'id': u['id'], 'username': u['username'],
            'name': u['name'], 'role': u['role'],
            'email': u['email'], 'last_login': datetime.utcnow(),
        }
        return self.current_user

    def logout(self):
        self.current_user = None
        return True

    def get_current_user(self):
        return self.current_user

    def is_authenticated(self):
        return self.current_user is not None

    def has_role(self, role):
        return self.current_user and self.current_user.get('role') == role

    def get_user_by_id(self, user_id):
        return User.get_by_id(user_id)

    def create_user(self, username, password, name, role='staff', email=None):
        uid = IDService.generate_id('user')
        User.create(uid, username, hash_password(password), name, role, email)
        return uid

    def check_database_setup(self):
        return User.check_exists()
