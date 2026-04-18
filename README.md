# Expense Tracker

A full-stack expense tracking application built with **Python + Flask** (backend), **React** (frontend), and **SQLite** (relational database).

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Project Structure](#project-structure)
3. [How to Run](#how-to-run)
4. [Key Technical Decisions](#key-technical-decisions)
5. [AI Usage](#ai-usage)
6. [Risks & Tradeoffs](#risks--tradeoffs)
7. [Extension Approach](#extension-approach)
8. [Running the Tests](#running-the-tests)

---

## Architecture Overview

```
┌─────────────────────────┐        HTTP / JSON        ┌──────────────────────────┐
│   React Frontend        │ ◄────────────────────────► │   Flask REST API         │
│   (Vite, port 5173)     │                            │   (port 5000)            │
│                         │                            │                          │
│  App.jsx                │                            │  app.py  (factory)       │
│  ├── ExpenseForm.jsx    │                            │  routes/expenses.py      │
│  ├── ExpenseList.jsx    │                            │  validators.py           │
│  └── api/expensesApi.js │                            │  database.py             │
└─────────────────────────┘                            └──────────┬───────────────┘
                                                                  │
                                                                  ▼
                                                       ┌──────────────────────┐
                                                       │   SQLite             │
                                                       │   expenses.db        │
                                                       └──────────────────────┘
```

The system is deliberately simple: one Flask Blueprint, one SQLite table, one React component tree. Each layer has a single responsibility and depends only on the layer below it.

---

## Project Structure

```
expense-tracker/
├── backend/
│   ├── app.py               # App factory — wires together Flask, CORS, DB, Blueprint
│   ├── database.py          # Connection management + schema initialisation
│   ├── validators.py        # Pure validation functions (no Flask dependency)
│   ├── requirements.txt     # Pinned dependencies
│   ├── routes/
│   │   └── expenses.py      # All CRUD endpoints for /api/expenses
│   └── tests/
│       ├── conftest.py          # Pytest fixtures (temp-file DB per test, test client)
│       ├── test_validators.py   # Unit tests — pure function tests, no network
│       └── test_expenses_api.py # Integration tests — full HTTP round-trips
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Root component — owns all shared state
│   │   ├── api/
│   │   │   └── expensesApi.js   # All fetch() calls isolated here
│   │   └── components/
│   │       ├── ExpenseForm.jsx  # Controlled form with mirrored validation
│   │       └── ExpenseList.jsx  # Displays expenses; handles loading/error states
│   └── index.html
│
└── README.md                    # This file
```

---

## How to Run

### Prerequisites
- Python 3.11+
- Node.js 18+

### Backend

```bash
cd expense-tracker/backend

# Install dependencies
pip install -r requirements.txt

# Start the Flask dev server
python app.py
# → Listening on http://127.0.0.1:5000
```

The SQLite database file (`expenses.db`) is created automatically on first run.

### Frontend

```bash
cd expense-tracker/frontend

# Install dependencies
npm install

# Start the Vite dev server
npm run dev
# → Open http://localhost:5173
```

---

## Key Technical Decisions

### 1. SQLite as the relational database
**Decision:** Use SQLite rather than Postgres or MySQL.  
**Rationale:** This is a single-user local application. SQLite requires zero setup — no server process, no credentials, no Docker. The `expenses.db` file is created automatically. For a production multi-user product, swapping to Postgres requires only a change to the `DATABASE` config string; all query code is identical.

### 2. Flask Blueprint for route isolation
**Decision:** All expense routes live in `routes/expenses.py` as a registered Blueprint, not inline in `app.py`.  
**Rationale:** Blueprints enforce a clear boundary between application setup and route logic. Adding a second resource (e.g. `/api/categories`) means creating a new file, not editing the existing one. This is the core of the *change resilience* criterion.

### 3. `validators.py` as a pure, dependency-free module
**Decision:** Validation lives in its own module with no Flask imports.  
**Rationale:** Pure functions that take `dict → (bool, str)` are trivially unit-testable — no server, no database, no mocking required. The frontend mirrors the same rules exactly (see `ExpenseForm.jsx :: validateForm()`), so the user gets instant feedback without a round-trip.

### 4. App factory pattern with `test_config`
**Decision:** `create_app()` accepts an optional `test_config` dict.  
**Rationale:** Tests call `create_app({"TESTING": True, "DATABASE": tmp_path})` to get a fully isolated Flask instance pointing at a temporary SQLite file. Every test starts with a clean slate; the file is deleted on teardown. Using a real temp file (rather than `:memory:`) is essential because SQLite `:memory:` databases are connection-scoped — each `sqlite3.connect(":memory:")` opens a *new, empty* database, so `init_db()` and route handlers would see different databases. This is the standard Flask testing pattern.

### 5. API layer isolated in `expensesApi.js`
**Decision:** Components never call `fetch()` directly; they import from `api/expensesApi.js`.  
**Rationale:** If the base URL or authentication headers change, exactly one file changes. Components stay free of async noise and are easier to read. Network errors are normalised into a single `Error` type before reaching the UI.

### 6. Optimistic UI on delete
**Decision:** `App.jsx` removes an expense from state immediately on delete, before the API call resolves.  
**Rationale:** Deletes feel instant. If the API call fails, the app rolls back by re-fetching and surfacing an error banner — the correct state is always restored.

### 7. Structured logging from day one
**Decision:** Every module uses `logging.getLogger(__name__)` with a consistent format (`timestamp [LEVEL] module — message`).  
**Rationale:** When something goes wrong in production, structured logs let you reconstruct the exact sequence of events. Every 400 and 500 response is logged at the appropriate level with the expense ID and error detail.

---

## AI Usage

This project was built with AI assistance (Gemini / Antigravity agent). The process was:

1. **AI generated the initial scaffold** — Flask app factory, Blueprint structure, `validators.py`, React component tree, and `expensesApi.js`.

2. **Human review at each step** — every generated file was read line-by-line before being accepted. Key decisions challenged and changed:
   - The AI initially used a module-level `DB_PATH` constant; this was redesigned to use `app.config["DATABASE"]` so tests could inject `:memory:` without monkey-patching.
   - The AI initially put fetch calls directly in components; these were moved to a dedicated `api/` layer.

3. **AI guided by `ai_instructions.md`** — constraints were written upfront to prevent the AI from generating code that violated the project's principles (no magic, no over-abstraction, no untested code).

4. **Tests were required before any route was considered "done"** — the AI was instructed not to mark a feature complete until corresponding test cases were written and passing.

5. **AI used for documentation** — docstrings, inline comments, and this README were drafted by the AI and edited for accuracy.

---

## Risks & Tradeoffs

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| SQLite file corruption under concurrent writes | Low (single-user) | High | Swap to Postgres before scaling; DB path is a single config change |
| No authentication | N/A (local tool) | High if deployed | Add Flask-Login or JWT before any public deployment |
| Frontend mirrors backend validation — they can drift | Low | Medium | `CATEGORIES` constant is documented to match `validators.py`; a future improvement would be exposing it from the API |
| SQLite temp-file tests don't catch file-permission errors | Low | Low | Acceptable tradeoff; temp files are deleted after each test |
| No pagination on `GET /api/expenses` | Low for personal use | Medium at scale | Add `?limit=&offset=` query params to the route |

---

## Extension Approach

The architecture is designed so that new features require **localised changes**:

- **New expense fields** (e.g. `notes`, `currency`): Add column in `init_db()`, update `validate_expense_input()`, update `INSERT`/`UPDATE` SQL. Frontend form gets a new field. No other files change.
- **New resource** (e.g. `/api/budgets`): Create `routes/budgets.py`, register the Blueprint in `app.py`. Zero changes to the expenses module.
- **Switch to Postgres**: Change `DATABASE` config from a file path to a connection string; swap `sqlite3` for `psycopg2`. Query syntax is compatible.
- **Add authentication**: Register a `flask-login` Blueprint and add `@login_required` to expense routes. Business logic stays unchanged.
- **Export to CSV**: Add `GET /api/expenses/export` that streams a CSV from the same `SELECT *` query already used by `get_all_expenses`.

---

## Running the Tests

```bash
cd expense-tracker/backend
pip install -r requirements.txt
pytest tests/ -v
```

Expected output:
```
tests/test_expenses_api.py::TestGetAllExpenses::test_returns_empty_list_when_no_expenses PASSED
tests/test_expenses_api.py::TestCreateExpense::test_creates_expense_and_returns_201      PASSED
tests/test_validators.py::TestValidExpenseInput::test_valid_payload_passes               PASSED
tests/test_validators.py::TestAmountValidation::test_boolean_amount_fails               PASSED
... (42 tests total)
== 42 passed in 0.48s ==
```
