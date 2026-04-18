"""
routes/expenses.py
------------------
Blueprint containing all CRUD routes for the /api/expenses resource.

Route summary
-------------
GET    /api/expenses          → list all expenses
POST   /api/expenses          → create a new expense
GET    /api/expenses/<id>     → fetch a single expense
PUT    /api/expenses/<id>     → replace an expense entirely
DELETE /api/expenses/<id>     → remove an expense

Every route follows the same pattern:
  1. Parse / extract input
  2. Validate input (delegate to validators.py)
  3. Execute the database operation
  4. Return a consistent JSON response
  5. Log any unexpected errors before returning 500

This keeps each handler short, readable, and easy to trace when something
goes wrong.
"""

import logging
from flask import Blueprint, jsonify, request, current_app

from database import get_db_connection
from validators import validate_expense_input

# ---------------------------------------------------------------------------
# Blueprint setup
# ---------------------------------------------------------------------------

expenses_bp = Blueprint("expenses", __name__)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper utilities (local to this module)
# ---------------------------------------------------------------------------

def _get_conn():
    """
    Open a connection using the DATABASE path stored in the active app config.
    Using current_app means tests can swap the path to ':memory:' via the
    test_config fixture without touching any module-level state.
    """
    return get_db_connection(current_app.config["DATABASE"])


def _row_to_dict(row) -> dict:
    """Convert a sqlite3.Row object to a plain Python dictionary."""
    return dict(row)


def _expense_not_found_response(expense_id: int):
    """Return a consistent 404 response when an expense ID does not exist."""
    return jsonify({"error": f"Expense with id={expense_id} was not found."}), 404



# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@expenses_bp.route("/api/expenses", methods=["GET"])
def get_all_expenses():
    """
    GET /api/expenses
    Retrieve every expense record, ordered by date (newest first).
    """
    connection = _get_conn()
    try:
        rows = connection.execute(
            "SELECT * FROM expenses ORDER BY date DESC"
        ).fetchall()
        expenses = [_row_to_dict(row) for row in rows]
        logger.info("Fetched %d expense(s).", len(expenses))
        return jsonify(expenses), 200

    except Exception as error:
        logger.exception("Unexpected error while fetching all expenses: %s", error)
        return jsonify({"error": "An internal server error occurred."}), 500

    finally:
        connection.close()


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["GET"])
def get_expense(expense_id: int):
    """
    GET /api/expenses/<id>
    Retrieve a single expense by its primary key.
    """
    connection = _get_conn()
    try:
        row = connection.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()

        if row is None:
            logger.warning("GET request for non-existent expense id=%d.", expense_id)
            return _expense_not_found_response(expense_id)

        logger.info("Fetched expense id=%d.", expense_id)
        return jsonify(_row_to_dict(row)), 200

    except Exception as error:
        logger.exception("Unexpected error while fetching expense id=%d: %s", expense_id, error)
        return jsonify({"error": "An internal server error occurred."}), 500

    finally:
        connection.close()


@expenses_bp.route("/api/expenses", methods=["POST"])
def create_expense():
    """
    POST /api/expenses
    Create a new expense record.

    Expected JSON body
    ------------------
    {
        "title":    "Grocery run",
        "amount":   54.75,
        "category": "Food",
        "date":     "2024-04-17"
    }
    """
    data = request.get_json(silent=True)

    # Guard against non-JSON or empty bodies.
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    is_valid, error_message = validate_expense_input(data)
    if not is_valid:
        logger.warning("Validation failed on POST /api/expenses: %s", error_message)
        return jsonify({"error": error_message}), 400

    connection = _get_conn()
    try:
        cursor = connection.execute(
            """
            INSERT INTO expenses (title, amount, category, date)
            VALUES (?, ?, ?, ?)
            """,
            (
                data["title"].strip(),
                data["amount"],
                data["category"],
                data["date"],
            ),
        )
        connection.commit()
        new_id = cursor.lastrowid
        logger.info("Created new expense id=%d: '%s'", new_id, data["title"].strip())

        # Return the newly created resource so the client does not need a
        # follow-up GET request.
        new_row = connection.execute(
            "SELECT * FROM expenses WHERE id = ?", (new_id,)
        ).fetchone()
        return jsonify(_row_to_dict(new_row)), 201

    except Exception as error:
        logger.exception("Unexpected error while creating expense: %s", error)
        return jsonify({"error": "An internal server error occurred."}), 500

    finally:
        connection.close()


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["PUT"])
def update_expense(expense_id: int):
    """
    PUT /api/expenses/<id>
    Replace all fields of an existing expense.

    The full set of fields (title, amount, category, date) must be
    supplied — partial updates are not supported on this route.
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    is_valid, error_message = validate_expense_input(data)
    if not is_valid:
        logger.warning("Validation failed on PUT /api/expenses/%d: %s", expense_id, error_message)
        return jsonify({"error": error_message}), 400

    connection = _get_conn()
    try:
        # Verify the record exists before attempting an update.
        existing = connection.execute(
            "SELECT id FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()

        if existing is None:
            logger.warning("PUT request for non-existent expense id=%d.", expense_id)
            return _expense_not_found_response(expense_id)

        connection.execute(
            """
            UPDATE expenses
               SET title = ?, amount = ?, category = ?, date = ?
             WHERE id = ?
            """,
            (
                data["title"].strip(),
                data["amount"],
                data["category"],
                data["date"],
                expense_id,
            ),
        )
        connection.commit()
        logger.info("Updated expense id=%d.", expense_id)

        updated_row = connection.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()
        return jsonify(_row_to_dict(updated_row)), 200

    except Exception as error:
        logger.exception("Unexpected error while updating expense id=%d: %s", expense_id, error)
        return jsonify({"error": "An internal server error occurred."}), 500

    finally:
        connection.close()


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id: int):
    """
    DELETE /api/expenses/<id>
    Remove an expense record permanently.
    """
    connection = _get_conn()
    try:
        existing = connection.execute(
            "SELECT id FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()

        if existing is None:
            logger.warning("DELETE request for non-existent expense id=%d.", expense_id)
            return _expense_not_found_response(expense_id)

        connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        connection.commit()
        logger.info("Deleted expense id=%d.", expense_id)

        # 200 with a confirmation message is friendlier for the frontend
        # than a bare 204 No Content.
        return jsonify({"message": f"Expense id={expense_id} deleted successfully."}), 200

    except Exception as error:
        logger.exception("Unexpected error while deleting expense id=%d: %s", expense_id, error)
        return jsonify({"error": "An internal server error occurred."}), 500

    finally:
        connection.close()
