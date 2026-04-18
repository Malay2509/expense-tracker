/**
 * ExpenseList.jsx
 * ---------------
 * Displays every expense as a table row. Handles three states:
 *   1. Loading  — spinner while fetch is in progress
 *   2. Error    — clear banner if the API is unreachable or returns an error
 *   3. Success  — table of expenses, each with a Delete button
 *
 * Props
 * -----
 * expenses   (array)    — expense objects from parent state
 * isLoading  (boolean)  — true while the initial fetch or a delete is running
 * error      (string|null) — error message from the parent, or null
 * onDelete   (function) — called with an expense id; parent handles the API call
 */

import "./ExpenseList.css";

// Category → colour mapping for the badge chips.
const CATEGORY_COLORS = {
  Food:          "#d97706",
  Travel:        "#0891b2",
  Utilities:     "#7c3aed",
  Health:        "#16a34a",
  Entertainment: "#db2777",
  Other:         "#6b7280",
};

export default function ExpenseList({ expenses, isLoading, error, onDelete }) {

  // --- State: loading ---
  if (isLoading) {
    return (
      <section className="card" aria-live="polite" aria-label="Loading expenses">
        <div className="list-loading">
          <div className="spinner" />
          <p className="loading-text">Loading expenses…</p>
        </div>
      </section>
    );
  }

  // --- State: error ---
  if (error) {
    return (
      <section className="card">
        <p className="alert alert-error" role="alert">
          ⚠ {error}
        </p>
        <p className="error-hint">
          Make sure the Flask backend is running, then refresh the page.
        </p>
      </section>
    );
  }

  // --- State: empty list ---
  if (expenses.length === 0) {
    return (
      <section className="card empty-state">
        <p className="empty-icon">💸</p>
        <p className="empty-message">No expenses yet. Add one above!</p>
      </section>
    );
  }

  // --- State: has data ---
  const total = expenses.reduce((sum, exp) => sum + exp.amount, 0);

  return (
    <section className="card" aria-label="Expense list">
      <div className="list-header">
        <h2 className="list-heading">All Expenses</h2>
        <span className="total-badge">
          Total: ₹{total.toFixed(2)}
        </span>
      </div>

      <div className="table-wrapper">
        <table className="expense-table">
          <thead>
            <tr>
              <th>Title</th>
              <th>Category</th>
              <th>Date</th>
              <th className="col-amount">Amount</th>
              <th className="col-action">Action</th>
            </tr>
          </thead>
          <tbody>
            {expenses.map(expense => (
              <ExpenseRow
                key={expense.id}
                expense={expense}
                onDelete={onDelete}
              />
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

// ---------------------------------------------------------------------------
// ExpenseRow — a single row in the table.
// Extracted as a sub-component so ExpenseList stays scannable.
// ---------------------------------------------------------------------------

function ExpenseRow({ expense, onDelete }) {
  const badgeColor = CATEGORY_COLORS[expense.category] || CATEGORY_COLORS.Other;

  return (
    <tr>
      <td className="col-title">{expense.title}</td>

      <td>
        <span
          className="category-badge"
          style={{ backgroundColor: `${badgeColor}18`, color: badgeColor }}
        >
          {expense.category}
        </span>
      </td>

      <td className="col-date">{formatDate(expense.date)}</td>

      <td className="col-amount">₹{expense.amount.toFixed(2)}</td>

      <td className="col-action">
        <button
          id={`delete-btn-${expense.id}`}
          className="btn btn-danger"
          onClick={() => onDelete(expense.id)}
          aria-label={`Delete expense: ${expense.title}`}
        >
          Delete
        </button>
      </td>
    </tr>
  );
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/**
 * Format "2024-04-17" → "17 Apr 2024" for readability.
 * Uses the Intl API — no external dependency needed.
 */
function formatDate(isoString) {
  const [year, month, day] = isoString.split("-").map(Number);
  const date = new Date(year, month - 1, day); // month is 0-indexed in JS Date
  return date.toLocaleDateString("en-IN", {
    day: "numeric", month: "short", year: "numeric",
  });
}
