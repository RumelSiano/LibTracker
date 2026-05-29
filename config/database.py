"""
Database module for LibTracker — PyMySQL.

Provides get_mysql_connection() which returns a raw PyMySQL connection
configured with DictCursor for dictionary-style row access.
"""

import pymysql
from config.settings import DATABASE_CONFIG


def get_mysql_connection(database=None):
    """Return a PyMySQL connection with DictCursor.

    All queries return rows as dicts keyed by column name.
    Callers are responsible for closing the connection.
    """
    params = {
        'host': DATABASE_CONFIG['host'],
        'user': DATABASE_CONFIG['user'],
        'password': DATABASE_CONFIG['password'],
        'charset': DATABASE_CONFIG.get('charset', 'utf8mb4'),
        'cursorclass': pymysql.cursors.DictCursor,
        'connect_timeout': 3,
        'read_timeout': 5,
        'write_timeout': 5,
    }
    db = database or DATABASE_CONFIG.get('database', 'libtracker')
    if db:
        params['database'] = db
    return pymysql.connect(**params)
