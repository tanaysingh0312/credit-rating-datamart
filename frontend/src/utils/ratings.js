export const VENDOR_CONFIG = {
  "Moody's": { color: '#818cf8', label: "Moody's" },
  'S&P': { color: '#10b981', label: 'S&P' },
  Fitch: { color: '#f59e0b', label: 'Fitch' },
};

export const RANK_TIER_LABELS = {
  1: 'AAA / Aaa',
  4: 'AA- / Aa3',
  7: 'A- / A3',
  10: 'BBB- / Baa3',
  13: 'BB- / Ba3',
  16: 'B- / B3',
  19: 'CCC- / Caa3',
  22: 'D / C',
};

export function getRatingBadgeClass(rank) {
  if (rank == null) return 'bg-slate-800 text-slate-300 border-slate-700';
  if (rank <= 4) return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
  if (rank <= 10) return 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30';
  if (rank <= 16) return 'bg-amber-500/15 text-amber-300 border-amber-500/30';
  return 'bg-rose-500/15 text-rose-300 border-rose-500/30';
}

export function buildMultiVendorChartData(history = []) {
  if (!history.length) return [];

  const chronological = [...history].sort(
    (a, b) => new Date(a.rating_start_date) - new Date(b.rating_start_date)
  );

  const byDate = new Map();
  for (const item of chronological) {
    const dateKey = new Date(item.rating_start_date).toISOString().slice(0, 10);
    if (!byDate.has(dateKey)) {
      byDate.set(dateKey, {
        date: dateKey,
        dateLabel: new Date(item.rating_start_date).toLocaleDateString(undefined, {
          month: 'short',
          day: 'numeric',
          year: '2-digit',
        }),
      });
    }
    const point = byDate.get(dateKey);
    if (item.rating_rank != null) {
      point[item.vendor_code] = item.rating_rank;
      point[`${item.vendor_code}_code`] = item.rating_code;
    }
  }

  return Array.from(byDate.values());
}

export function formatShortDate(dateValue) {
  if (!dateValue) return '—';
  return new Date(dateValue).toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}
