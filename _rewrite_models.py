# -*- coding: utf-8 -*-
"""Rewrite all models as pure PyMySQL data connectors."""
def w(path, content):
    with open(path,'w',encoding='utf-8') as f: f.write(content)
    print(f'  {path}')

# --- base_model.py (keep as PyMySQL base) ---
w('models/base_model.py', '''"""Base Model -- PyMySQL data connector."""
from config.database import get_mysql_connection

class BaseModel:
    def get_connection(self):
        return get_mysql_connection()
''')

# --- book_model.py ---
w('models/book_model.py', '''"""Books, Categories, Borrowings -- PyMySQL data connectors."""
from config.database import get_mysql_connection

class BooksDatabase:
    def __init__(self):
        self.DB_NAME = "libtracker"
    def get_connection(self):
        return get_mysql_connection(database=self.DB_NAME)

    # --- Categories ---
    def get_all_categories(self):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT id,name,description FROM categories ORDER BY name")
        r = cur.fetchall(); cur.close(); c.close(); return r
    def add_category(self, name, description):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("INSERT INTO categories (name,description) VALUES (%s,%s)",(name.strip(),description))
        c.commit(); lid = cur.lastrowid; cur.close(); c.close(); return lid
    def update_category(self, category_id, name, description):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("UPDATE categories SET name=%s,description=%s WHERE id=%s",(name.strip(),description,category_id))
        c.commit(); cur.close(); c.close()
    def delete_category(self, category_id):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("DELETE FROM categories WHERE id=%s",(category_id,))
        c.commit(); cur.close(); c.close()

    # --- Books ---
    def add_book(self, title, author, isbn, category, publisher, pub_year, copies, avail, purpose, desc):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("INSERT INTO books (title,author,isbn,category,publisher,publication_year,copies,available_copies,purpose,description) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(title,author,isbn,category,publisher,pub_year,copies,avail,purpose,desc))
        c.commit(); lid = cur.lastrowid; cur.close(); c.close(); return lid
    def search_books(self, query, params):
        c = self.get_connection(); cur = c.cursor()
        cur.execute(query, params); r = cur.fetchall(); cur.close(); c.close(); return r
    def get_book_by_id(self, book_id):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT * FROM books WHERE id=%s",(book_id,)); r = cur.fetchone(); cur.close(); c.close(); return r
    def get_categories(self):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT DISTINCT category FROM books ORDER BY category"); r = cur.fetchall(); cur.close(); c.close(); return r
    def update_book(self, book_id, title, author, isbn, category, publisher, pub_year, copies, purpose, desc):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("UPDATE books SET title=%s,author=%s,isbn=%s,category=%s,publisher=%s,publication_year=%s,copies=%s,purpose=%s,description=%s WHERE id=%s",(title,author,isbn,category,publisher,pub_year,copies,purpose,desc,book_id))
        c.commit(); rc = cur.rowcount; cur.close(); c.close(); return rc
    def delete_book(self, book_id):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("DELETE FROM books WHERE id=%s",(book_id,)); c.commit(); rc = cur.rowcount; cur.close(); c.close(); return rc
    def get_all_books(self):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT * FROM books ORDER BY title"); r = cur.fetchall(); cur.close(); c.close(); return r
    def get_available_books(self):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT * FROM books ORDER BY title"); r = cur.fetchall(); cur.close(); c.close(); return r

    # --- Borrowings ---
    def find_member_by_name(self, name):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT id,name FROM members WHERE name LIKE %s LIMIT 1",(f"%{name}%",)); r = cur.fetchone(); cur.close(); c.close(); return r
    def create_guest_member(self, member_id, name):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("INSERT INTO members (id,name,email,phone,address,membership_type,status) VALUES (%s,%s,'guest@library.com','N/A','N/A','Guest','Active')",(member_id,name))
        c.commit(); cur.close(); c.close()
    def get_book_availability(self, book_id):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT available_copies FROM books WHERE id=%s",(book_id,)); r = cur.fetchone(); cur.close(); c.close(); return r
    def insert_borrowing(self, book_id, member_id, borrow_date, due_date):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("INSERT INTO borrowings (book_id,member_id,borrow_date,due_date,status) VALUES (%s,%s,%s,%s,'Borrowed')",(book_id,member_id,borrow_date,due_date))
        cur.execute("UPDATE books SET available_copies=available_copies-1 WHERE id=%s",(book_id,))
        c.commit(); cur.close(); c.close()
    def get_borrowing(self, borrowing_id):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT book_id,member_id,status,borrow_date,due_date FROM borrowings WHERE id=%s",(borrowing_id,)); r = cur.fetchone(); cur.close(); c.close(); return r
    def mark_borrowing_returned(self, borrowing_id, return_date):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT book_id FROM borrowings WHERE id=%s",(borrowing_id,)); row = cur.fetchone()
        cur.execute("UPDATE borrowings SET status='Returned',return_date=%s WHERE id=%s",(return_date,borrowing_id))
        cur.execute("UPDATE books SET available_copies=available_copies+1 WHERE id=%s",(row['book_id'],))
        c.commit(); cur.close(); c.close()
    def get_recent_borrowings(self, limit):
        c = self.get_connection(); cur = c.cursor()
        cur.execute("SELECT * FROM borrowings ORDER BY borrow_date DESC LIMIT %s",(limit,)); r = cur.fetchall(); cur.close(); c.close(); return r
''')

# --- auth_model.py ---
w('models/auth_model.py', '''"""Authentication data connector -- PyMySQL."""
from config.database import get_mysql_connection

class DatabaseAuth:
    def __init__(self):
        self.connection = None
    def connect(self):
        self.connection = get_mysql_connection("libtracker")
    def disconnect(self):
        if self.connection: self.connection.close(); self.connection = None

    def get_user_by_credential(self, username):
        self.connect(); cur = self.connection.cursor()
        cur.execute("SELECT id,username,password,name,role,email,last_login FROM users WHERE (username=%s OR email=%s) AND active=1",(username,username))
        r = cur.fetchone(); cur.close(); self.disconnect(); return r

    def update_last_login(self, user_id, login_time):
        self.connect(); cur = self.connection.cursor()
        cur.execute("UPDATE users SET last_login=%s WHERE id=%s",(login_time,user_id))
        self.connection.commit(); cur.close(); self.disconnect()

    def create_user(self, user_id, username, hashed_pw, name, role, email):
        self.connect(); cur = self.connection.cursor()
        cur.execute("INSERT INTO users (id,username,password,name,role,email,active) VALUES (%s,%s,%s,%s,%s,%s,1)",(user_id,username,hashed_pw,name,role,email))
        self.connection.commit(); cur.close(); self.disconnect()

    def get_user_by_id(self, user_id):
        self.connect(); cur = self.connection.cursor()
        cur.execute("SELECT id,username,name,role,email,last_login FROM users WHERE id=%s AND active=1",(user_id,))
        r = cur.fetchone(); cur.close(); self.disconnect(); return r

    def check_database_setup(self):
        self.connect(); cur = self.connection.cursor()
        cur.execute("SHOW TABLES LIKE 'users'"); r = cur.fetchone(); cur.close(); self.disconnect(); return r is not None
''')

# --- fine_model.py ---
w('models/fine_model.py', '''"""Fines data connector -- PyMySQL."""
from config.database import get_mysql_connection

class FineModel:
    def create_fine(self, member_id, amount, fine_type, borrowing_id, days_overdue, reason, issued_date):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("INSERT INTO fines (member_id,borrowing_id,fine_type,amount,days_overdue,reason,issued_date,status) VALUES (%s,%s,%s,%s,%s,%s,%s,'pending')",(member_id,borrowing_id,fine_type,amount,days_overdue,reason,issued_date))
        c.commit(); lid = cur.lastrowid; cur.close(); c.close(); return lid
    def get_member_fines(self, member_id):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT f.*,m.name as member_name,b.id as book_id FROM fines f LEFT JOIN members m ON f.member_id=m.id LEFT JOIN borrowings b ON f.borrowing_id=b.id WHERE f.member_id=%s ORDER BY f.issued_date DESC",(member_id,))
        r = cur.fetchall(); cur.close(); c.close(); return r
    def get_member_fines_by_status(self, member_id, status):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT f.*,m.name as member_name,b.id as book_id FROM fines f LEFT JOIN members m ON f.member_id=m.id LEFT JOIN borrowings b ON f.borrowing_id=b.id WHERE f.member_id=%s AND f.status=%s ORDER BY f.issued_date DESC",(member_id,status))
        r = cur.fetchall(); cur.close(); c.close(); return r
    def get_all_fines(self):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT f.*,m.name as member_name,m.email as member_email,bk.title as book_title FROM fines f LEFT JOIN members m ON f.member_id=m.id LEFT JOIN borrowings b ON f.borrowing_id=b.id LEFT JOIN books bk ON b.book_id=bk.id ORDER BY f.issued_date DESC")
        r = cur.fetchall(); cur.close(); c.close(); return r
    def get_all_fines_by_status(self, status):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT f.*,m.name as member_name,m.email as member_email,bk.title as book_title FROM fines f LEFT JOIN members m ON f.member_id=m.id LEFT JOIN borrowings b ON f.borrowing_id=b.id LEFT JOIN books bk ON b.book_id=bk.id WHERE f.status=%s ORDER BY f.issued_date DESC",(status,))
        r = cur.fetchall(); cur.close(); c.close(); return r
    def pay_fine(self, fine_id, paid_date, amount, payment_method):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("UPDATE fines SET status='paid',paid_date=%s,paid_amount=%s,payment_method=%s WHERE id=%s",(paid_date,amount,payment_method,fine_id))
        c.commit(); cur.close(); c.close()
    def waive_fine(self, fine_id, waived_by, reason):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("UPDATE fines SET status='waived',waived_by=%s,waived_reason=%s WHERE id=%s",(waived_by,reason,fine_id))
        c.commit(); cur.close(); c.close()
    def get_member_total_outstanding(self, member_id):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT COALESCE(SUM(amount),0) as total FROM fines WHERE member_id=%s AND status='pending'",(member_id,))
        r = cur.fetchone(); cur.close(); c.close(); return r
    def get_fine_statistics(self):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("SELECT COUNT(*) as c FROM fines WHERE status='pending'"); pending = cur.fetchone()
        cur.execute("SELECT COUNT(*) as c FROM fines WHERE status='paid'"); paid = cur.fetchone()
        cur.execute("SELECT COUNT(*) as c FROM fines WHERE status='waived'"); waived = cur.fetchone()
        cur.execute("SELECT COALESCE(SUM(amount),0) as c FROM fines WHERE status='pending'"); tp = cur.fetchone()
        cur.execute("SELECT COALESCE(SUM(paid_amount),0) as c FROM fines WHERE status='paid'"); tc = cur.fetchone()
        cur.close(); c.close(); return pending, paid, waived, tp, tc
    def delete_fine(self, fine_id):
        c = get_mysql_connection(); cur = c.cursor()
        cur.execute("DELETE FROM fines WHERE id=%s",(fine_id,)); c.commit(); cur.close(); c.close()
''')

# --- member_model.py ---
w('models/member_model.py', '''"""Members data connector -- PyMySQL."""
from config.database import get_mysql_connection

class MemberDatabase:
    def __init__(self):
        self.connection = None
    def connect(self):
        self.connection = get_mysql_connection()
    def close(self):
        if self.connection: self.connection.close()
    def get_all_members(self):
        self.connect(); cur = self.connection.cursor()
        cur.execute("SELECT id as member_id,name,email,phone,COALESCE(joined_date,join_date) as join_date,COALESCE(status,'Active') as status FROM members ORDER BY id DESC")
        r = cur.fetchall(); self.close(); return r
    def add_member(self, member_id, name, email, phone, address, membership_type, join_date, status):
        self.connect(); cur = self.connection.cursor()
        cur.execute("INSERT INTO members (id,name,email,phone,address,membership_type,joined_date,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",(member_id,name,email,phone,address,membership_type,join_date,status))
        self.connection.commit(); self.close()
    def update_member(self, member_id, name, email, phone, address, membership_type, status):
        self.connect(); cur = self.connection.cursor()
        cur.execute("UPDATE members SET name=%s,email=%s,phone=%s,address=%s,membership_type=%s,status=%s WHERE id=%s",(name,email,phone,address,membership_type,status,member_id))
        self.connection.commit(); rc = cur.rowcount; self.close(); return rc
    def delete_member(self, member_id):
        self.connect(); cur = self.connection.cursor()
        cur.execute("DELETE FROM members WHERE id=%s",(member_id,)); self.connection.commit(); rc = cur.rowcount; self.close(); return rc
    def deactivate_member(self, member_id):
        self.connect(); cur = self.connection.cursor()
        cur.execute("UPDATE members SET status='Inactive' WHERE id=%s",(member_id,)); self.connection.commit(); rc = cur.rowcount; self.close(); return rc
    def get_member_history(self, member_id):
        self.connect(); cur = self.connection.cursor()
        cur.execute("SELECT b.title,l.borrow_date,l.return_date,l.status FROM loans l JOIN books b ON l.book_id=b.book_id WHERE l.member_id=%s ORDER BY l.borrow_date DESC",(member_id,))
        r = cur.fetchall(); self.close(); return r
    def search_members(self, search_term):
        self.connect(); cur = self.connection.cursor()
        p = f"%{search_term}%"
        cur.execute("SELECT id as member_id,name,email,phone,COALESCE(joined_date,join_date) as join_date,COALESCE(status,'Active') as status FROM members WHERE name LIKE %s OR email LIKE %s OR id LIKE %s ORDER BY id DESC",(p,p,p))
        r = cur.fetchall(); self.close(); return r
''')

# --- report_model.py (delete -- use __init__.py instead) ---
import os
os.remove('models/report_model.py')
print('  models/report_model.py DELETED')

# --- models/__init__.py ---
w('models/__init__.py', '''from .base_model import BaseModel
from .book_model import BooksDatabase
from .auth_model import DatabaseAuth
from .user_model import UserDatabase
from .fine_model import FineModel
from .member_model import MemberDatabase
''')

print('All 6 model files rewritten as PyMySQL connectors.')
