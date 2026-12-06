import { Search, Sparkles, Trash2 } from "lucide-react";
import { formatINR } from "../api";
import { CATEGORIES } from "./AddExpenseCard";

export default function TransactionsTable({
  transactions,
  search,
  onSearchChange,
  selectedCategory,
  onCategoryFilterChange,
  onUpdateCategory,
  onDelete,
  loading,
}) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5">
        <div>
          <h2 className="text-base font-semibold text-white">
            Recent Transactions
          </h2>
          <p className="text-xs text-slate-400">
            Showing latest {transactions.length} matching records • Change any category inline to override AI
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search merchant..."
              value={search}
              onChange={(e) => onSearchChange(e.target.value)}
              className="pl-9 pr-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 w-full sm:w-56"
            />
          </div>

          <select
            value={selectedCategory}
            onChange={(e) => onCategoryFilterChange(e.target.value)}
            className="px-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-indigo-500"
          >
            <option value="All">All Categories</option>
            {CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-slate-800 text-xs text-slate-400 uppercase tracking-wider">
              <th className="py-3 pr-4">Date</th>
              <th className="py-3 pr-4">Description</th>
              <th className="py-3 pr-4">Category</th>
              <th className="py-3 pr-4">Source</th>
              <th className="py-3 pr-4 text-right">Amount</th>
              <th className="py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70 text-sm">
            {loading && transactions.length === 0 ? (
              <tr>
                <td colSpan="6" className="py-8 text-center text-slate-500">
                  Loading transactions...
                </td>
              </tr>
            ) : transactions.length === 0 ? (
              <tr>
                <td colSpan="6" className="py-8 text-center text-slate-500">
                  No transactions found.
                </td>
              </tr>
            ) : (
              transactions.map((tx) => (
                <tr key={tx.id} className="hover:bg-slate-800/30 transition">
                  <td className="py-3 pr-4 text-slate-400 whitespace-nowrap">
                    {tx.date}
                  </td>
                  <td className="py-3 pr-4 text-slate-100 font-medium">
                    {tx.description}
                  </td>
                  <td className="py-3 pr-4">
                    <select
                      value={tx.category}
                      onChange={(e) => onUpdateCategory(tx.id, e.target.value)}
                      className="px-2.5 py-1 text-xs bg-slate-950 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500 cursor-pointer"
                    >
                      {CATEGORIES.map((cat) => (
                        <option key={cat} value={cat}>
                          {cat}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="py-3 pr-4 whitespace-nowrap">
                    {tx.is_auto_categorized ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 text-xs rounded-full bg-violet-500/15 text-violet-300 border border-violet-500/25">
                        <Sparkles className="w-3 h-3" />
                        AI
                        {tx.confidence != null
                          ? ` • ${Math.round(tx.confidence * 100)}%`
                          : ""}
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2 py-0.5 text-xs rounded-full bg-slate-800 text-slate-300 border border-slate-700">
                        Manual
                      </span>
                    )}
                  </td>
                  <td className="py-3 pr-4 text-right font-semibold text-white whitespace-nowrap">
                    {formatINR(tx.amount)}
                  </td>
                  <td className="py-3 text-right">
                    <button
                      onClick={() => onDelete(tx.id)}
                      title="Delete transaction"
                      className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 rounded-lg transition cursor-pointer"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}