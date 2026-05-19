import os
import re
import sqlite3

from flask import current_app

SQLITE_PARAM_RE = re.compile(r'%s')


def translate_query(query):
    return SQLITE_PARAM_RE.sub('?', query)


class SQLiteCursor:
    def __init__(self, cursor, dictionary=False):
        self._cursor = cursor
        self._dictionary = dictionary

    def execute(self, query, params=None):
        if params is None:
            return self._cursor.execute(translate_query(query))
        return self._cursor.execute(translate_query(query), params)

    def executemany(self, query, seq_of_params):
        return self._cursor.executemany(translate_query(query), seq_of_params)

    def fetchall(self):
        rows = self._cursor.fetchall()
        if self._dictionary and rows is not None:
            return [dict(row) if row is not None else None for row in rows]
        return rows

    def fetchone(self):
        row = self._cursor.fetchone()
        if self._dictionary and row is not None:
            return dict(row)
        return row

    def close(self):
        return self._cursor.close()

    def __getattr__(self, name):
        return getattr(self._cursor, name)


class SQLiteConnectionWrapper:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self, dictionary=False):
        cursor = self._conn.cursor()
        return SQLiteCursor(cursor, dictionary=dictionary)

    def commit(self):
        return self._conn.commit()

    def close(self):
        return self._conn.close()

    def __getattr__(self, name):
        return getattr(self._conn, name)


def get_db_connection(app):
    db_type = app.config.get('DB_TYPE', 'sqlite').lower()

    if db_type == 'mysql':
        import mysql.connector
        return mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB']
        )

    # Default to SQLite when MySQL is unavailable or not configured
    sqlite_path = app.config['SQLITE_PATH']
    os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
    conn = sqlite3.connect(sqlite_path, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return SQLiteConnectionWrapper(conn)
