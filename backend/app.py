"""
app.py
------
Application entry point.

Responsibilities
----------------
1. Configure structured logging so every log line carries a timestamp,
   severity level, and the module that emitted the message.
2. Initialise the SQLite database schema (runs only if the table is missing).
3. Register the expenses Blueprint.
4. Enable CORS so the React frontend (running on a different port) can
   call the API during development.
5. Start the development server when executed directly.

Usage
-----
    python app.py
"""

import logging
from flask import Flask
from flask_cors import CORS

from database import init_db
from routes.expenses import expenses_bp


# ---------------------------------------------------------------------------
# Logging configuration
# Must be called before any logger is used so that Flask's own log messages
# are also captured in the same format.
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  [%(levelname)-8s]  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

def create_app(test_config: dict | None = None) -> Flask:
    """
    Create and configure the Flask application.

    Parameters
    ----------
    test_config : dict, optional
        When provided, these key/value pairs are merged into the app config
        BEFORE the database is initialised.  Used by the pytest fixtures to
        point the app at an in-memory SQLite database so tests never touch
        the real expenses.db file.

        Recognised keys:
            TESTING  (bool)  — enables Flask's test mode
            DATABASE (str)   — file path or ':memory:' for the SQLite DB

    Keeping setup in a factory function makes it easy to create
    isolated app instances in tests without touching the global state.
    """
    app = Flask(__name__)

    # Sensible production defaults.
    app.config.setdefault("DATABASE", "expenses.db")

    # Merge any test overrides supplied by the caller.
    if test_config:
        app.config.update(test_config)

    # Allow all origins in development.
    # Restrict this to specific origins before going to production.
    CORS(app)

    # Initialise the database schema on first run.
    with app.app_context():
        init_db(db_path=app.config["DATABASE"])

    # Register route blueprints.
    app.register_blueprint(expenses_bp)

    logger.info("Flask application created and configured successfully.")
    return app


# ---------------------------------------------------------------------------
# Development server
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    flask_app = create_app()
    logger.info("Starting development server on http://127.0.0.1:5000")
    # debug=True enables the interactive reloader and detailed error pages.
    # Never use debug=True in a production environment.
    flask_app.run(debug=True, port=5000)
