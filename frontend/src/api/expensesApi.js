/**
 * expensesApi.js
 * --------------
 * All HTTP communication with the Flask backend lives here.
 * Components should NEVER call fetch() directly — they use these functions.
 *
 * This boundary means:
 *  - If the base URL changes, only this file needs updating.
 *  - Components stay free of fetch/async noise and are easier to read.
 *  - Network errors are normalised into a single Error type before they
 *    reach the UI, so components just catch one kind of failure.
 */

const BASE_URL = "http://127.0.0.1:5000/api/expenses";

/**
 * Shared fetch wrapper.
 * Throws an Error (with a human-readable message) on any non-2xx response
 * OR if the network is unreachable.
 */
async function request(url, options = {}) {
  let response;

  try {
    response = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    // fetch() itself threw — server is likely unreachable.
    throw new Error(
      "Cannot reach the server. Make sure the Flask backend is running on port 5000."
    );
  }

  if (!response.ok) {
    // Server responded with a 4xx / 5xx — parse the error body if possible.
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || `Server error: ${response.status}`);
  }

  return response.json();
}

// ---------------------------------------------------------------------------
// Public API functions
// ---------------------------------------------------------------------------

/** Fetch every expense, newest first. */
export function getAllExpenses() {
  return request(BASE_URL);
}

/** Create a new expense. Expects { title, amount, category, date }. */
export function createExpense(expenseData) {
  return request(BASE_URL, {
    method: "POST",
    body: JSON.stringify(expenseData),
  });
}

/** Replace all fields of an existing expense. */
export function updateExpense(id, expenseData) {
  return request(`${BASE_URL}/${id}`, {
    method: "PUT",
    body: JSON.stringify(expenseData),
  });
}

/** Permanently remove an expense by ID. */
export function deleteExpense(id) {
  return request(`${BASE_URL}/${id}`, { method: "DELETE" });
}
