"""Database setup helper for EDtech.

Run this script after configuring the DB_TYPE environment variable.
It will execute the appropriate SQL schema file for MySQL or SQLite.
"""
import os
import sqlite3

from app.config import Config


def load_schema(schema_path):
    with open(schema_path, 'r', encoding='utf-8') as f:
        return f.read()


def initialize_database(config):
    db_type = config.DB_TYPE.lower()

    if db_type == 'mysql':
        import mysql.connector
        from mysql.connector import Error

        schema_path = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')

        try:
            print('Connecting to MySQL server...')
            conn = mysql.connector.connect(host=config.MYSQL_HOST, user=config.MYSQL_USER, password=config.MYSQL_PASSWORD)
            cursor = conn.cursor()

            schema_sql = load_schema(schema_path)
            print('Executing MySQL schema...')
            for result in cursor.execute(schema_sql, multi=True):
                if result.with_rows:
                    result.fetchall()

            conn.commit()
            print('MySQL schema applied successfully.')
        except Error as e:
            print('MySQL Error:', e)
            print('Make sure MySQL server is installed, running, and the credentials are correct.')
        except FileNotFoundError:
            print(f'Could not find schema file: {schema_path}')
        finally:
            try:
                cursor.close()
                conn.close()
            except Exception:
                pass

    else:
        schema_path = os.path.join(os.path.dirname(__file__), 'database', 'schema_sqlite.sql')

        try:
            sqlite_path = config.SQLITE_PATH
            os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)

            print('Connecting to SQLite database...')
            conn = sqlite3.connect(sqlite_path)
            conn.execute('PRAGMA foreign_keys = ON')
            schema_sql = load_schema(schema_path)
            print('Executing SQLite schema...')
            conn.executescript(schema_sql)
            conn.commit()
            print('SQLite schema applied successfully.')
        except FileNotFoundError:
            print(f'Could not find schema file: {schema_path}')
        except Exception as e:
            print('SQLite Error:', e)
        finally:
            try:
                conn.close()
            except Exception:
                pass


if __name__ == '__main__':
    config = Config()
    print('EDtech database setup helper')
    print('Using DB_TYPE:', config.DB_TYPE)
    if config.DB_TYPE.lower() == 'sqlite':
        print('Using SQLite path:', config.SQLITE_PATH)
    else:
        print('Using MySQL host:', config.MYSQL_HOST)
        print('Using MySQL user:', config.MYSQL_USER)
        print('Using MySQL database:', config.MYSQL_DB)

    initialize_database(config)
