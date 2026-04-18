"""
validators.py
-------------
Pure validation functions for expense input data.

Every function returns a tuple of (is_valid: bool, error_message: str).
Keeping validation separate from routes makes both easier to read and test.

Allowed categories are defined as a module-level constant so they
can be imported in tests and the frontend docs without importing Flask.
"""

ALLOWED_CATEGORIES = {"Food", "Travel", "Utilities", "Health", "Entertainment", "Other"}


def validate_expense_input(data: dict) -> tuple[bool, str]:
    """
    Validate the fields required to create or update an expense.

    Rules
    -----
    - title    : must be present and non-empty after stripping whitespace
    - amount   : must be a positive number (int or float)
    - category : must be one of ALLOWED_CATEGORIES
    - date     : must be present and match YYYY-MM-DD format

    Returns (True, "") on success.
    Returns (False, "<reason>") on the first validation failure found.
    """

    # --- title ---
    title = data.get("title", "")
    if not isinstance(title, str) or not title.strip():
        return False, "Field 'title' is required and must be a non-empty string."

    # --- amount ---
    amount = data.get("amount")
    if amount is None:
        return False, "Field 'amount' is required."

    # Guard against booleans slipping through (bool is a subclass of int in Python)
    if isinstance(amount, bool):
        return False, "Field 'amount' must be a number, not a boolean."

    if not isinstance(amount, (int, float)):
        return False, "Field 'amount' must be a numeric value (e.g. 49.99)."

    if amount <= 0:
        return False, "Field 'amount' must be greater than zero."

    # --- category ---
    category = data.get("category", "")
    if not isinstance(category, str) or not category.strip():
        return False, "Field 'category' is required."

    if category not in ALLOWED_CATEGORIES:
        return False, (
            f"Field 'category' must be one of: {', '.join(sorted(ALLOWED_CATEGORIES))}."
        )

    # --- date ---
    date = data.get("date", "")
    if not isinstance(date, str) or not date.strip():
        return False, "Field 'date' is required (format: YYYY-MM-DD)."

    if not _is_valid_date(date):
        return False, "Field 'date' must be a valid date in YYYY-MM-DD format."

    return True, ""


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _is_valid_date(date_string: str) -> bool:
    """Return True if date_string is a valid YYYY-MM-DD date."""
    from datetime import datetime
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
        return True
    except ValueError:
        return False
