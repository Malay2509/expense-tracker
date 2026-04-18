/**
 * ExpenseForm.jsx
 * ---------------
 * Controlled form for adding a new expense.
 *
 * Props
 * -----
 * onExpenseAdded (function) — called with the newly created expense object
 *                             so the parent can prepend it to the list without
 *                             a full page reload.
 *
 * Responsibilities
 * ----------------
 * 1. Maintain local form state (the fields the user is typing into).
 * 2. Run frontend validation BEFORE hitting the network — matches the backend
 *    rules exactly so the user gets instant, specific feedback.
 * 3. Call the API and surface any server-side error in the UI.
 * 4. Reset the form on success and notify the parent.
 */

import { useState } from "react";
import { createExpense } from "../api/expensesApi";
import "./ExpenseForm.css";

// Must match the ALLOWED_CATEGORIES constant in the Python backend (validators.py).
const CATEGORIES = ["Food", "Travel", "Utilities", "Health", "Entertainment", "Other"];

// Starting state, extracted as a constant so the reset is always consistent.
const EMPTY_FORM = {
  title:    "",
  amount:   "",
  category: "Food",
  date:     "",
};

export default function ExpenseForm({ onExpenseAdded }) {
  const [form,        setForm]        = useState(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState({});   // per-field validation messages
  const [apiError,    setApiError]    = useState(null); // server / network error message
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg,  setSuccessMsg]  = useState(null);

  // ---------------------------------------------------------------------------
  // Event handlers
  // ---------------------------------------------------------------------------

  function handleChange(event) {
    const { name, value } = event.target;
    setForm(prev => ({ ...prev, [name]: value }));

    // Clear the field-level error as soon as the user starts correcting it.
    if (fieldErrors[name]) {
      setFieldErrors(prev => ({ ...prev, [name]: null }));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setApiError(null);
    setSuccessMsg(null);

    // ---- Frontend validation ----
    const errors = validateForm(form);
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return; // stop — do not call the API
    }

    // ---- API call ----
    setIsSubmitting(true);
    try {
      const newExpense = await createExpense({
        title:    form.title.trim(),
        amount:   parseFloat(form.amount),
        category: form.category,
        date:     form.date,
      });

      setSuccessMsg(`"${newExpense.title}" added successfully.`);
      setForm(EMPTY_FORM);
      setFieldErrors({});
      onExpenseAdded(newExpense); // tell the parent to update its list
    } catch (error) {
      // Network failure or server-side validation error: show it clearly.
      setApiError(error.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  // ---------------------------------------------------------------------------
  // Render
  // ---------------------------------------------------------------------------

  return (
    <section className="card expense-form-card" aria-labelledby="form-heading">
      <h2 id="form-heading" className="form-heading">Add New Expense</h2>

      {/* Success banner */}
      {successMsg && (
        <p className="alert alert-success" role="status">{successMsg}</p>
      )}

      {/* API / network error banner */}
      {apiError && (
        <p className="alert alert-error" role="alert">⚠ {apiError}</p>
      )}

      <form onSubmit={handleSubmit} noValidate>
        {/* Title */}
        <div className="field-group">
          <label htmlFor="title">Title</label>
          <input
            id="title"
            name="title"
            type="text"
            value={form.title}
            onChange={handleChange}
            placeholder="e.g. Grocery run"
            aria-describedby={fieldErrors.title ? "title-error" : undefined}
            className={fieldErrors.title ? "input-error" : ""}
          />
          {fieldErrors.title && (
            <span id="title-error" className="field-error">{fieldErrors.title}</span>
          )}
        </div>

        {/* Amount */}
        <div className="field-group">
          <label htmlFor="amount">Amount (₹)</label>
          <input
            id="amount"
            name="amount"
            type="number"
            min="0.01"
            step="0.01"
            value={form.amount}
            onChange={handleChange}
            placeholder="e.g. 250.00"
            aria-describedby={fieldErrors.amount ? "amount-error" : undefined}
            className={fieldErrors.amount ? "input-error" : ""}
          />
          {fieldErrors.amount && (
            <span id="amount-error" className="field-error">{fieldErrors.amount}</span>
          )}
        </div>

        {/* Category */}
        <div className="field-group">
          <label htmlFor="category">Category</label>
          <select
            id="category"
            name="category"
            value={form.category}
            onChange={handleChange}
          >
            {CATEGORIES.map(cat => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
        </div>

        {/* Date */}
        <div className="field-group">
          <label htmlFor="date">Date</label>
          <input
            id="date"
            name="date"
            type="date"
            value={form.date}
            onChange={handleChange}
            aria-describedby={fieldErrors.date ? "date-error" : undefined}
            className={fieldErrors.date ? "input-error" : ""}
          />
          {fieldErrors.date && (
            <span id="date-error" className="field-error">{fieldErrors.date}</span>
          )}
        </div>

        <button
          id="submit-expense-btn"
          type="submit"
          className="btn btn-primary submit-btn"
          disabled={isSubmitting}
        >
          {isSubmitting ? "Adding…" : "Add Expense"}
        </button>
      </form>
    </section>
  );
}

// ---------------------------------------------------------------------------
// Pure validation function — no hooks, no side-effects, easy to unit-test.
// Rules must mirror the backend validators.py exactly.
// ---------------------------------------------------------------------------

function validateForm(form) {
  const errors = {};

  if (!form.title.trim()) {
    errors.title = "Title is required.";
  }

  const amount = parseFloat(form.amount);
  if (form.amount === "" || isNaN(amount)) {
    errors.amount = "Amount is required and must be a number.";
  } else if (amount <= 0) {
    errors.amount = "Amount must be greater than zero.";
  }

  if (!form.date) {
    errors.date = "Date is required.";
  }

  return errors;
}
