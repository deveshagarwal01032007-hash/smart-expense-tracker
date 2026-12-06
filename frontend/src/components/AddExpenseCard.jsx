import { useEffect, useRef, useState } from "react";
import { PlusCircle, Sparkles, Upload } from "lucide-react";
import { createTransaction, predictCategory, uploadCsv } from "../api";

export const CATEGORIES = [
  "Food & Dining",
  "Groceries",
  "Transport",
  "Shopping",
  "Bills & Utilities",
  "Entertainment",
  "Health & Fitness",
];

export default function AddExpenseCard({ onSuccess }) {
  const today = new Date().toLocaleDateString("en-CA");
  const [date, setDate] = useState(today);
  const [description, setDescription] = useState("");
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState("AUTO");

  const [aiPreview, setAiPreview] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const fileInputRef = useRef(null);

  // Debounced live NLP prediction as the user types
  useEffect(() => {
    if (category !== "AUTO" || description.trim().length < 3) {
      setAiPreview(null);
      return;
    }

    let active = true;
    const timer = setTimeout(async () => {
      try {
        const res = await predictCategory(description.trim());
        if (active) setAiPreview(res);
      } catch {
        if (active) setAiPreview(null);
      }
    }, 300);

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [description, category]);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setMessage("");

    const numAmount = Number(amount);
    if (!description.trim() || !numAmount || numAmount <= 0) {
      setError("Please enter a valid description and positive amount.");
      return;
    }

    try {
      setSubmitting(true);
      const created = await createTransaction({
        date,
        description: description.trim(),
        amount: numAmount,
        category: category === "AUTO" ? null : category,
      });

      setDescription("");
      setAmount("");
      setAiPreview(null);
      setMessage(
        `Added "${created.description}" under ${created.category}${
          created.is_auto_categorized ? " (Auto-categorized by AI)" : ""
        }`
      );
      onSuccess();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleCsvChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setMessage("");

    try {
      setUploading(true);
      const res = await uploadCsv(file);
      setMessage(`Imported ${res.inserted} transactions from ${file.name}!`);
      onSuccess();
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
        <div>
          <h2 className="text-base font-semibold text-white">Add Expense</h2>
          <p className="text-xs text-slate-400">
            Leave category on Auto-detect to let your NLP model classify it
          </p>
        </div>

        <div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv"
            onChange={handleCsvChange}
            className="hidden"
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="flex items-center gap-2 px-3 py-2 text-xs font-medium bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 rounded-lg transition cursor-pointer disabled:opacity-50"
          >
            <Upload className="w-3.5 h-3.5 text-indigo-400" />
            {uploading ? "Uploading CSV..." : "Import Bank CSV"}
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-12 gap-3">
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Date</label>
          <input
            type="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            required
            className="w-full px-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-indigo-500"
          />
        </div>

        <div className="md:col-span-4">
          <label className="block text-xs text-slate-400 mb-1">Description</label>
          <input
            type="text"
            placeholder="e.g. UPI/ZOMATO ORDER 4821"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
            className="w-full px-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
          />
        </div>

        <div className="md:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Amount (₹)</label>
          <input
            type="number"
            step="0.01"
            min="1"
            placeholder="450"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            required
            className="w-full px-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
          />
        </div>

        <div className="md:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Category</label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-2 text-sm bg-slate-950 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-indigo-500"
          >
            <option value="AUTO">Auto-detect (AI)</option>
            {CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>

        <div className="md:col-span-2 flex items-end">
          <button
            type="submit"
            disabled={submitting}
            className="w-full flex items-center justify-center gap-2 px-4 py-2 text-sm font-semibold bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg transition cursor-pointer disabled:opacity-50"
          >
            <PlusCircle className="w-4 h-4" />
            {submitting ? "Adding..." : "Add"}
          </button>
        </div>
      </form>

      {/* Live AI Prediction Badge */}
      {aiPreview && (
        <div className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-violet-500/10 border border-violet-500/30 text-xs text-violet-300">
          <Sparkles className="w-3.5 h-3.5 text-violet-400" />
          <span>
            AI Preview: <strong className="text-white">{aiPreview.predicted_category}</strong>{" "}
            ({Math.round(aiPreview.confidence * 100)}% confidence)
          </span>
        </div>
      )}

      {message && (
        <p className="mt-3 text-xs text-emerald-400">{message}</p>
      )}
      {error && (
        <p className="mt-3 text-xs text-rose-400">{error}</p>
      )}
    </div>
  );
}