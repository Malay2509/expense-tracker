"""
tests/test_validators.py
------------------------
Unit tests for the pure validation functions in validators.py.

Because validators.py has zero Flask/SQLite dependencies, these tests are
extremely fast — no server, no database, just plain function calls.

Each test targets one specific rule so that a failure pinpoints exactly which
constraint is broken.
"""

import pytest
from validators import validate_expense_input, ALLOWED_CATEGORIES


# ---------------------------------------------------------------------------
# Helper: build a valid base payload that all tests can mutate
# ---------------------------------------------------------------------------

def valid_payload(**overrides):
    """Return a complete, valid expense dict, optionally overriding fields."""
    base = {
        "title":    "Grocery run",
        "amount":   49.99,
        "category": "Food",
        "date":     "2024-04-17",
    }
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# Happy-path tests
# ---------------------------------------------------------------------------

class TestValidExpenseInput:
    def test_valid_payload_passes(self):
        ok, msg = validate_expense_input(valid_payload())
        assert ok is True
        assert msg == ""

    def test_integer_amount_passes(self):
        """Integers are also valid amounts (not just floats)."""
        ok, _ = validate_expense_input(valid_payload(amount=100))
        assert ok is True

    def test_every_allowed_category_passes(self):
        for cat in ALLOWED_CATEGORIES:
            ok, _ = validate_expense_input(valid_payload(category=cat))
            assert ok is True, f"Category '{cat}' should be valid"


# ---------------------------------------------------------------------------
# Title validation
# ---------------------------------------------------------------------------

class TestTitleValidation:
    def test_missing_title_fails(self):
        payload = valid_payload()
        del payload["title"]
        ok, msg = validate_expense_input(payload)
        assert ok is False
        assert "title" in msg.lower()

    def test_empty_title_fails(self):
        ok, msg = validate_expense_input(valid_payload(title=""))
        assert ok is False
        assert "title" in msg.lower()

    def test_whitespace_only_title_fails(self):
        ok, msg = validate_expense_input(valid_payload(title="   "))
        assert ok is False
        assert "title" in msg.lower()

    def test_non_string_title_fails(self):
        ok, msg = validate_expense_input(valid_payload(title=123))
        assert ok is False


# ---------------------------------------------------------------------------
# Amount validation
# ---------------------------------------------------------------------------

class TestAmountValidation:
    def test_missing_amount_fails(self):
        payload = valid_payload()
        del payload["amount"]
        ok, msg = validate_expense_input(payload)
        assert ok is False
        assert "amount" in msg.lower()

    def test_zero_amount_fails(self):
        ok, msg = validate_expense_input(valid_payload(amount=0))
        assert ok is False
        assert "amount" in msg.lower()

    def test_negative_amount_fails(self):
        ok, msg = validate_expense_input(valid_payload(amount=-10))
        assert ok is False

    def test_string_amount_fails(self):
        ok, msg = validate_expense_input(valid_payload(amount="fifty"))
        assert ok is False
        assert "amount" in msg.lower()

    def test_boolean_amount_fails(self):
        """True is a subclass of int in Python; validator must reject it."""
        ok, msg = validate_expense_input(valid_payload(amount=True))
        assert ok is False

    def test_very_small_positive_amount_passes(self):
        ok, _ = validate_expense_input(valid_payload(amount=0.01))
        assert ok is True


# ---------------------------------------------------------------------------
# Category validation
# ---------------------------------------------------------------------------

class TestCategoryValidation:
    def test_missing_category_fails(self):
        payload = valid_payload()
        del payload["category"]
        ok, msg = validate_expense_input(payload)
        assert ok is False
        assert "category" in msg.lower()

    def test_invalid_category_fails(self):
        ok, msg = validate_expense_input(valid_payload(category="Snacks"))
        assert ok is False
        assert "category" in msg.lower()

    def test_case_sensitive_category_fails(self):
        """Categories are case-sensitive; 'food' != 'Food'."""
        ok, _ = validate_expense_input(valid_payload(category="food"))
        assert ok is False

    def test_empty_category_fails(self):
        ok, _ = validate_expense_input(valid_payload(category=""))
        assert ok is False


# ---------------------------------------------------------------------------
# Date validation
# ---------------------------------------------------------------------------

class TestDateValidation:
    def test_missing_date_fails(self):
        payload = valid_payload()
        del payload["date"]
        ok, msg = validate_expense_input(payload)
        assert ok is False
        assert "date" in msg.lower()

    def test_empty_date_fails(self):
        ok, msg = validate_expense_input(valid_payload(date=""))
        assert ok is False

    def test_wrong_format_date_fails(self):
        ok, msg = validate_expense_input(valid_payload(date="17-04-2024"))
        assert ok is False
        assert "date" in msg.lower()

    def test_non_existent_date_fails(self):
        """Feb 30 is not a real date."""
        ok, msg = validate_expense_input(valid_payload(date="2024-02-30"))
        assert ok is False

    def test_valid_leap_day_passes(self):
        ok, _ = validate_expense_input(valid_payload(date="2024-02-29"))
        assert ok is True
