"""
database.py
-----------
Manages the SQLite connection lifecycle and schema initialization.

All other modules should import `get_db_connection` from here —
they must never open a raw sqlite3 connection directly.
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)

# Default database file path — overridden by the app config (e.g. ':memory:' in tests).
_DEFAULT_DB_PATH = "expenses.db"


def get_db_connection(db_path: str = _DEFAULT_DB_PATH):
    """
    Open and return a SQLite connection with row_factory set to
    sqlite3.Row so that rows behave like dictionaries.
    The caller is responsible for closing the connection.

    Parameters
    ----------
    db_path : str
        File path to the SQLite database, or ':memory:' for an in-memory DB.
    """
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row  # enables dict-like column access
    return connection


def init_db(db_path: str = _DEFAULT_DB_PATH):
    """
    Create the expenses table if it does not already exist.
    This is called once when the Flask app starts up.

    Schema
    ------
    id       : auto-incrementing primary key
    title    : short description of the expense (cannot be empty)
    amount   : cost in currency units (must be a positive number)
    category : e.g. Food, Travel, Utilities (optional label)
    date     : ISO-8601 date string, e.g. "2024-04-17"

    Parameters
    ----------
    db_path : str
        File path to the SQLite database, or ':memory:' for an in-memory DB.
    """
    logger.info("Initialising database at '%s'", db_path)

    connection = get_db_connection(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                title    TEXT    NOT NULL,
                amount   REAL    NOT NULL,
                category TEXT    NOT NULL,
                date     TEXT    NOT NULL
            )
            """
        )
        connection.commit()
        logger.info("Database initialised successfully.")
    except Exception as error:
        logger.exception("Failed to initialise the database: %s", error)
        raise
    finally:
        connection.close()
