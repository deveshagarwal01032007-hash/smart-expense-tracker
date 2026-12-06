import { useCallback, useEffect, useState } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import {
  deleteTransaction,
  fetchForecast,
  fetchSummary,
  fetchTransactions,
  updateTransaction,
} from "./api";
import KpiCards from "./components/KpiCards";
import ChartsSection from "./components/ChartsSection";
import AddExpenseCard from "./components/AddExpenseCard";
import TransactionsTable from "./components/TransactionsTable";

export default function App() {
  const [summary, setSummary] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [transactions, setTransactions] = useState([]);

  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadAnalytics = useCallback(async () => {
    const [summaryData, forecastData] = await Promise.all([
      fetchSummary(),
      fetchForecast(),
    ]);
    setSummary(summaryData);
    setForecast(forecastData);
  }, []);

  const loadTransactions = useCallback(async () => {
    const txData = await fetchTransactions({
      category: selectedCategory,
      search,
      limit: 100,
    });
    setTransactions(txData);
  }, [selectedCategory, search]);

  const loadAll = useCallback(async () => {
    try {
      setLoading(true);
      setError("");
      await Promise.all([loadAnalytics(), loadTransactions()]);
    } catch (err) {
      setError(err.message || "Could not connect to FastAPI backend");
    } finally {
      setLoading(false);
    }
  }, [loadAnalytics, loadTransactions]);

  useEffect(() => {
    loadAnalytics().catch((err) =>
      setError(err.message || "Could not connect to FastAPI backend")
    );
  }, [loadAnalytics]);

  // Debounce search/filter queries cleanly
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(true);
      loadTransactions()
        .catch((err) => setError(err.message))
        .finally(() => setLoading(false));
    }, 200);
    return () => clearTimeout(timer);
  }, [loadTransactions]);

  async function handleUpdateCategory(id, newCategory) {
    try {
      await updateTransaction(id, { category: newCategory });
      await loadAll();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(id) {
    try {
      await deleteTransaction(id);
      await loadAll();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900/60 backdrop-blur sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-white">
              Smart Expense Tracker
            </h1>
            <p className="text-xs text-slate-400">
              NLP Auto-Categorization & ML Spend Forecasting
            </p>
          </div>
          <button
            onClick={loadAll}
            disabled={loading}
            className="flex items-center gap-2 px-3 py-1.5 text-xs font-medium bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg transition cursor-pointer disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {error && (
          <div className="flex items-center gap-3 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>
              {error} — Make sure FastAPI is running on{" "}
              <code className="underline">http://127.0.0.1:8000</code>.
            </span>
          </div>
        )}

        <KpiCards summary={summary} forecast={forecast} />
        <AddExpenseCard onSuccess={loadAll} />
        <ChartsSection summary={summary} />
        <TransactionsTable
          transactions={transactions}
          search={search}
          onSearchChange={setSearch}
          selectedCategory={selectedCategory}
          onCategoryFilterChange={setSelectedCategory}
          onUpdateCategory={handleUpdateCategory}
          onDelete={handleDelete}
          loading={loading}
        />
      </main>
    </div>
  );
}