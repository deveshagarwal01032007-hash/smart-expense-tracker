import { Calendar, Sparkles, TrendingUp, Wallet } from "lucide-react";
import { formatINR } from "../api";

export default function KpiCards({ summary, forecast }) {
  const avgDaily =
    forecast && forecast.day_of_month > 0
      ? forecast.spent_so_far / forecast.day_of_month
      : 0;

  const cards = [
    {
      title: "Total Tracked Spend",
      value: formatINR(summary?.total_spend),
      subtitle: `${summary?.total_transactions ?? 0} total transactions`,
      icon: Wallet,
      accent: "text-sky-400 bg-sky-500/10 border-sky-500/20",
    },
    {
      title: "This Month So Far",
      value: formatINR(forecast?.spent_so_far),
      subtitle: forecast
        ? `${forecast.year_month} • Day ${forecast.day_of_month} of ${forecast.days_in_month}`
        : "Loading...",
      icon: Calendar,
      accent: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20",
    },
    {
      title: "AI Projected Month-End",
      value: formatINR(forecast?.projected_month_end),
      subtitle: forecast
        ? `ML Forecaster • ~${formatINR(forecast.expected_remaining)} remaining`
        : "Loading...",
      icon: Sparkles,
      accent: "text-violet-400 bg-violet-500/10 border-violet-500/30",
      highlight: true,
    },
    {
      title: "Avg. Daily Spend (Month)",
      value: formatINR(avgDaily),
      subtitle: `${forecast?.tx_count_so_far ?? 0} transactions this month`,
      icon: TrendingUp,
      accent: "text-amber-400 bg-amber-500/10 border-amber-500/20",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <div
            key={card.title}
            className={`rounded-2xl p-5 border transition ${
              card.highlight
                ? "bg-gradient-to-br from-slate-900 to-violet-950/40 border-violet-500/30"
                : "bg-slate-900 border-slate-800"
            }`}
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
                {card.title}
              </span>
              <div className={`p-2 rounded-xl border ${card.accent}`}>
                <Icon className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white mb-1">{card.value}</div>
            <p className="text-xs text-slate-400">{card.subtitle}</p>
          </div>
        );
      })}
    </div>
  );
}