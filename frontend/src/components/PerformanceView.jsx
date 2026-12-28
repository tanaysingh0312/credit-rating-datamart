import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, Layers, Repeat } from 'lucide-react';

export default function PerformanceView({ analytics, onInspectSecurity }) {
  if (!analytics) {
    return (
      <div className="bg-dark-card rounded-2xl border border-dark-border p-10 text-center text-slate-400">
        Loading analytics metrics...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-dark-card p-6 rounded-2xl border border-dark-border">
          <div className="flex items-center justify-between mb-2">
            <p className="text-slate-400 text-xs uppercase font-bold tracking-widest">
              Initial Loads
            </p>
            <Layers className="w-4 h-4 text-primary-light" />
          </div>
          <p className="text-3xl font-bold text-primary-light">{analytics.initial_loads}</p>
          <p className="text-xs text-slate-500 mt-2">Baseline security-vendor records</p>
        </div>

        <div className="bg-dark-card p-6 rounded-2xl border border-dark-border">
          <div className="flex items-center justify-between mb-2">
            <p className="text-slate-400 text-xs uppercase font-bold tracking-widest">
              SCD Transitions
            </p>
            <Repeat className="w-4 h-4 text-pink-400" />
          </div>
          <p className="text-3xl font-bold text-pink-400">{analytics.rating_changes}</p>
          <p className="text-xs text-slate-500 mt-2">Historical upgrades &amp; downgrades tracked</p>
        </div>

        <div className="bg-dark-card p-6 rounded-2xl border border-dark-border">
          <div className="flex items-center justify-between mb-2">
            <p className="text-slate-400 text-xs uppercase font-bold tracking-widest">
              Active Agencies
            </p>
            <AlertTriangle className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="text-3xl font-bold text-emerald-400">
            {analytics.vendor_coverage?.length || 0}
          </p>
          <p className="text-xs text-slate-500 mt-2">Normalized onto 22-tier rank scale</p>
        </div>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-dark-card p-6 rounded-2xl border border-dark-border">
          <h3 className="font-bold text-lg text-slate-100 mb-1">Agency Coverage</h3>
          <p className="text-xs text-slate-400 mb-6">
            Active vs. total historical SCD Type-2 records per agency
          </p>
          <div className="h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.vendor_coverage}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff0d" vertical={false} />
                <XAxis dataKey="vendor_code" stroke="#64748b" fontSize={12} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={12} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    border: '1px solid rgba(99, 102, 241, 0.3)',
                    borderRadius: '10px',
                  }}
                />
                <Legend />
                <Bar dataKey="active_count" name="Active" fill="#6366f1" radius={[6, 6, 0, 0]} />
                <Bar
                  dataKey="historical_count"
                  name="Total SCD Rows"
                  fill="#10b981"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-dark-card p-6 rounded-2xl border border-dark-border">
          <h3 className="font-bold text-lg text-slate-100 mb-1">Credit Quality Distribution</h3>
          <p className="text-xs text-slate-400 mb-6">
            Active ratings grouped by standardized investment &amp; speculative tiers
          </p>
          <div className="h-[280px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.tier_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff0d" vertical={false} />
                <XAxis dataKey="tier" stroke="#64748b" fontSize={10} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={12} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    border: '1px solid rgba(99, 102, 241, 0.3)',
                    borderRadius: '10px',
                  }}
                />
                <Bar dataKey="count" name="Active Ratings" fill="#f59e0b" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="bg-dark-card rounded-2xl border border-dark-border overflow-hidden">
        <div className="p-6 border-b border-dark-border">
          <h3 className="font-bold text-lg text-slate-100">Top Divergent Securities Watchlist</h3>
          <p className="text-xs text-slate-400">
            Ranked by cross-agency rating tier spread (click a row to view full SCD trail)
          </p>
        </div>
        <div className="divide-y divide-dark-border">
          {analytics.top_divergent_securities?.map((item) => (
            <button
              key={item.security_id}
              type="button"
              onClick={() => onInspectSecurity(item.security_id)}
              className="w-full text-left px-6 py-4 hover:bg-white/[0.02] transition-colors flex flex-wrap items-center justify-between gap-4"
            >
              <div>
                <p className="font-bold text-sm text-slate-100">
                  {item.security_id}{' '}
                  <span className="text-xs font-normal text-slate-400">({item.exchange_code})</span>
                </p>
                <p className="text-xs text-slate-400 mt-0.5 font-mono">{item.ratings_summary}</p>
              </div>
              <span
                className={`text-xs px-3 py-1 rounded-full font-semibold ${
                  item.divergence_score >= 5
                    ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                    : 'bg-slate-800 text-slate-300'
                }`}
              >
                Spread: {item.divergence_score} tiers
              </span>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}
