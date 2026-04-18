/**
 * App.jsx
 * -------
 * Root component. Owns ALL shared state and orchestrates the two child
 * components (ExpenseForm and ExpenseList).
 *
 * State
 * -----
 * expenses  — the master list fetched from the backend
 * isLoading — true during initial fetch or a delete operation
 * error     — holds an error message string if ANY API call fails, else null
 *
 * Data flow
 * ---------
 * App fetches expenses on mount  →  passes them to ExpenseList for display.
 * ExpenseForm calls onExpenseAdded → App prepends the new item to state
 *                                    (no re-fetch needed).
 * ExpenseList calls onDelete      → App calls the API + removes from state.
 *
 * This unidirectional flow keeps each component's responsibility clear.
 */

import { useState, useEffect } from "react";
import ExpenseForm from "./components/ExpenseForm";
import ExpenseList from "./components/ExpenseList";
import { getAllExpenses, deleteExpense } from "./api/expensesApi";
import "./App.css";

export default function App() {
  const [expenses,  setExpenses]  = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error,     setError]     = useState(null);

  // ---------------------------------------------------------------------------
  // Initial data fetch
  // ---------------------------------------------------------------------------

  useEffect(() => {
    async function fetchExpenses() {
      try {
        const data = await getAllExpenses();
        setExpenses(data);
      } catch (err) {
        // Capture the message so ExpenseList can display it.
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    }

    fetchExpenses();
  }, []); // empty deps → runs once on mount

  // ---------------------------------------------------------------------------
  // Handlers passed down to children
  // ---------------------------------------------------------------------------

  /**
   * Called by ExpenseForm after a successful POST.
   * Prepend to state so the new item appears at the top instantly.
   */
  function handleExpenseAdded(newExpense) {
    setExpenses(prev => [newExpense, ...prev]);
  }

  /**
   * Called by ExpenseList when the user clicks a Delete button.
   * Optimistically remove from UI, then confirm via API.
   */
  async function handleDelete(id) {
    // Optimistic update: remove straight away so the UI feels instant.
    setExpenses(prev => prev.filter(exp => exp.id !== id));

    try {
      await deleteExpense(id);
    } catch (err) {
      // Roll back if the API call failed — refetch to get the real state.
      setError(`Delete failed: ${err.message}`);
      try {
        const data = await getAllExpenses();
        setExpenses(data);
      } catch {
        // If the refetch also fails, the error banner is already visible.
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Render
  // ---------------------------------------------------------------------------

  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="header-inner">
          <span className="header-icon">💰</span>
          <div>
            <h1 className="app-title">Expense Tracker</h1>
            <p className="app-subtitle">Track where your money goes, simply.</p>
          </div>
        </div>
      </header>

      <main className="app-main">
        <ExpenseForm onExpenseAdded={handleExpenseAdded} />
        <ExpenseList
          expenses={expenses}
          isLoading={isLoading}
          error={error}
          onDelete={handleDelete}
        />
      </main>
    </div>
  );
}
