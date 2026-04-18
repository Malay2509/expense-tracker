"""
tests/test_expenses_api.py
--------------------------
Integration tests for all five REST endpoints exposed by the expenses Blueprint.

Each test runs against an isolated in-memory SQLite database (see conftest.py),
so tests are fully independent and leave no files on disk.

The Flask test client is used directly — no real HTTP server is started,
which keeps the test suite fast and deterministic.
"""

import json
import pytest


# ---------------------------------------------------------------------------
# Fixtures / helpers
# ---------------------------------------------------------------------------

VALID_EXPENSE = {
    "title":    "Grocery run",
    "amount":   54.75,
    "category": "Food",
    "date":     "2024-04-17",
}


def post_expense(client, payload=None):
    """POST a single expense to the API; returns the Response object."""
    if payload is None:
        payload = VALID_EXPENSE
    return client.post(
        "/api/expenses",
        data=json.dumps(payload),
        content_type="application/json",
    )


# ---------------------------------------------------------------------------
# GET /api/expenses
# ---------------------------------------------------------------------------

class TestGetAllExpenses:
    def test_returns_empty_list_when_no_expenses(self, client):
        response = client.get("/api/expenses")
        assert response.status_code == 200
        assert response.get_json() == []

    def test_returns_list_after_creation(self, client):
        post_expense(client)
        response = client.get("/api/expenses")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["title"] == "Grocery run"

    def test_expenses_ordered_newest_first(self, client):
        post_expense(client, {**VALID_EXPENSE, "date": "2024-01-01", "title": "Older"})
        post_expense(client, {**VALID_EXPENSE, "date": "2024-06-15", "title": "Newer"})
        data = client.get("/api/expenses").get_json()
        assert data[0]["title"] == "Newer"
        assert data[1]["title"] == "Older"


# ---------------------------------------------------------------------------
# GET /api/expenses/<id>
# ---------------------------------------------------------------------------

class TestGetSingleExpense:
    def test_returns_expense_by_id(self, client):
        created = post_expense(client).get_json()
        response = client.get(f"/api/expenses/{created['id']}")
        assert response.status_code == 200
        assert response.get_json()["title"] == "Grocery run"

    def test_returns_404_for_missing_id(self, client):
        response = client.get("/api/expenses/9999")
        assert response.status_code == 404
        assert "error" in response.get_json()


# ---------------------------------------------------------------------------
# POST /api/expenses
# ---------------------------------------------------------------------------

class TestCreateExpense:
    def test_creates_expense_and_returns_201(self, client):
        response = post_expense(client)
        assert response.status_code == 201
        data = response.get_json()
        assert data["id"] is not None
        assert data["title"] == "Grocery run"
        assert data["amount"] == 54.75
        assert data["category"] == "Food"
        assert data["date"] == "2024-04-17"

    def test_strips_whitespace_from_title(self, client):
        response = post_expense(client, {**VALID_EXPENSE, "title": "  Petrol  "})
        assert response.status_code == 201
        assert response.get_json()["title"] == "Petrol"

    def test_rejects_missing_title(self, client):
        payload = {k: v for k, v in VALID_EXPENSE.items() if k != "title"}
        response = post_expense(client, payload)
        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_rejects_zero_amount(self, client):
        response = post_expense(client, {**VALID_EXPENSE, "amount": 0})
        assert response.status_code == 400

    def test_rejects_negative_amount(self, client):
        response = post_expense(client, {**VALID_EXPENSE, "amount": -5})
        assert response.status_code == 400

    def test_rejects_invalid_category(self, client):
        response = post_expense(client, {**VALID_EXPENSE, "category": "Snacks"})
        assert response.status_code == 400

    def test_rejects_bad_date_format(self, client):
        response = post_expense(client, {**VALID_EXPENSE, "date": "17/04/2024"})
        assert response.status_code == 400

    def test_rejects_non_json_body(self, client):
        response = client.post("/api/expenses", data="not json", content_type="text/plain")
        assert response.status_code == 400

    def test_rejects_empty_body(self, client):
        response = client.post("/api/expenses", content_type="application/json")
        assert response.status_code == 400


# ---------------------------------------------------------------------------
# PUT /api/expenses/<id>
# ---------------------------------------------------------------------------

class TestUpdateExpense:
    def test_updates_expense_and_returns_200(self, client):
        created = post_expense(client).get_json()
        updated_payload = {**VALID_EXPENSE, "title": "Updated title", "amount": 99.0}
        response = client.put(
            f"/api/expenses/{created['id']}",
            data=json.dumps(updated_payload),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["title"] == "Updated title"
        assert data["amount"] == 99.0

    def test_returns_404_for_nonexistent_id(self, client):
        response = client.put(
            "/api/expenses/9999",
            data=json.dumps(VALID_EXPENSE),
            content_type="application/json",
        )
        assert response.status_code == 404

    def test_rejects_invalid_payload_on_update(self, client):
        created = post_expense(client).get_json()
        bad = {**VALID_EXPENSE, "amount": -1}
        response = client.put(
            f"/api/expenses/{created['id']}",
            data=json.dumps(bad),
            content_type="application/json",
        )
        assert response.status_code == 400


# ---------------------------------------------------------------------------
# DELETE /api/expenses/<id>
# ---------------------------------------------------------------------------

class TestDeleteExpense:
    def test_deletes_expense_and_returns_200(self, client):
        created = post_expense(client).get_json()
        response = client.delete(f"/api/expenses/{created['id']}")
        assert response.status_code == 200
        assert "deleted" in response.get_json()["message"].lower()

    def test_expense_no_longer_retrievable_after_delete(self, client):
        created = post_expense(client).get_json()
        client.delete(f"/api/expenses/{created['id']}")
        response = client.get(f"/api/expenses/{created['id']}")
        assert response.status_code == 404

    def test_returns_404_for_nonexistent_id(self, client):
        response = client.delete("/api/expenses/9999")
        assert response.status_code == 404
