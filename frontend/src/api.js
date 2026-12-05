const API_BASE = "http://127.0.0.1:8000";

async function handleResponse(res) {
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export async function fetchSummary() {
  const res = await fetch(`${API_BASE}/analytics/summary`);
  return handleResponse(res);
}

export async function fetchForecast() {
  const res = await fetch(`${API_BASE}/analytics/forecast`);
  return handleResponse(res);
}

export async function fetchTransactions({ category = "", search = "", limit = 100 } = {}) {
  const params = new URLSearchParams({ limit: String(limit) });
  if (category && category !== "All") params.set("category", category);
  if (search.trim()) params.set("search", search.trim());
  const res = await fetch(`${API_BASE}/transactions?${params.toString()}`);
  return handleResponse(res);
}

export async function predictCategory(description) {
  const res = await fetch(`${API_BASE}/predict-category`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ description }),
  });
  return handleResponse(res);
}

export async function createTransaction(payload) {
  const res = await fetch(`${API_BASE}/transactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
}

export async function updateTransaction(id, payload) {
  const res = await fetch(`${API_BASE}/transactions/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
}

export async function deleteTransaction(id) {
  const res = await fetch(`${API_BASE}/transactions/${id}`, {
    method: "DELETE",
  });
  return handleResponse(res);
}

export async function uploadCsv(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/transactions/upload-csv`, {
    method: "POST",
    body: formData,
  });
  return handleResponse(res);
}

export function formatINR(amount) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount || 0);
}