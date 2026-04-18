"""
conftest.py
-----------
Pytest fixtures shared across all test modules.

The `app` fixture creates an isolated Flask application instance pointing at
a temporary SQLite database file so tests never touch the real expenses.db.

WHY NOT :memory:?
-----------------
SQLite's ':memory:' databases are connection-scoped — every call to
sqlite3.connect(':memory:') opens a completely separate, empty database.
Since our route handlers open their own connection on each request, they
would see an empty database even after init_db() ran on a different
connection.

Using a temporary *file* instead means every connection in the same test
process shares the same on-disk state, which matches real application
behaviour.  The file is deleted automatically when the fixture tears down.

The `client` fixture wraps the app in Flask's built-in test client, which
lets tests make HTTP requests without actually running a server.
"""

import os
import tempfile
import pytest
from app import create_app


@pytest.fixture()
def app():
    """
    Create and yield a Flask app configured for testing.

    A fresh temporary SQLite file is created for each test so tests are
    fully isolated.  The file is removed on teardown.
    """
    # Create a temp file and immediately close it; we just need the path.
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)

    test_app = create_app(test_config={
        "TESTING": True,
        "DATABASE": db_path,
    })

    yield test_app

    # Teardown: remove the temp database file.
    os.unlink(db_path)


@pytest.fixture()
def client(app):
    """Return a test client for the given app fixture."""
    return app.test_client()

