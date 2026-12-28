import { AlertTriangle, BarChart3, Database, ShieldCheck } from 'lucide-react';

function StatCard({ label, value, icon, badge, badgeTone = 'neutral' }) {
  const badgeClasses =
    badgeTone === 'warn'
      ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
      : badgeTone === 'good'
      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
      : 'bg-slate-800 text-slate-400';

  return (
    <div className="bg-dark-card rounded-2xl border border-dark-border p-5 shadow-lg group hover:border-primary/50 transition-all">
      <div className="flex justify-between items-start mb-4">
        <div className="p-3 bg-slate-900 rounded-xl group-hover:scale-105 transition-transform">
          {icon}
        </div>
        {badge && (
          <span className={`text-[10px] px-2.5 py-1 rounded-full font-semibold ${badgeClasses}`}>
            {badge}
          </span>
        )}
      </div>
      <p className="text-slate-400 text-xs font-semibold uppercase tracking-wider mb-1">{label}</p>
      <h4 className="text-2xl font-bold text-slate-100">{value}</h4>
    </div>
  );
}

export default function StatCards({ stats }) {
  const anomalies = stats?.anomalous_securities_count ?? 0;

  return (
    <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-6 mb-8">
      <StatCard
        label="Total Securities"
        value={stats?.total_securities ?? 0}
        icon={<Database className="text-primary w-5 h-5" />}
        badge={`${stats?.total_historical_records ?? 0} SCD Rows`}
      />
      <StatCard
        label="Active Ratings"
        value={stats?.active_ratings ?? 0}
        icon={<ShieldCheck className="text-emerald-500 w-5 h-5" />}
        badge="Current Snapshot"
        badgeTone="good"
      />
      <StatCard
        label="Avg Divergence"
        value={stats?.avg_divergence_score ?? 0}
        icon={<AlertTriangle className="text-amber-500 w-5 h-5" />}
        badge={anomalies > 0 ? `${anomalies} Anomaly` : 'Aligned'}
        badgeTone={anomalies > 0 ? 'warn' : 'good'}
      />
      <StatCard
        label="Vendor Agreement"
        value={`${stats?.vendor_agreement_pct ?? 0}%`}
        icon={<BarChart3 className="text-pink-500 w-5 h-5" />}
        badge="Cross-Agency"
      />
    </section>
  );
}
