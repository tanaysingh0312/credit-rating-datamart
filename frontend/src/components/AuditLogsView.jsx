import { useState } from 'react';
import { History } from 'lucide-react';

export default function AuditLogsView({ logs }) {
  const [filter, setFilter] = useState('ALL');

  const filteredLogs = logs.filter((log) => {
    if (filter === 'ALL') return true;
    return log.event === filter;
  });

  return (
    <section className="bg-dark-card rounded-2xl border border-dark-border overflow-hidden shadow-xl">
      <div className="p-6 border-b border-dark-border flex flex-wrap justify-between items-center gap-4">
        <div>
          <h3 className="font-bold text-lg text-slate-100">System Activity Logs</h3>
          <p className="text-xs text-slate-400">Recent SCD Type-2 ingestion &amp; transition events</p>
        </div>

        <div className="flex items-center gap-2">
          {[
            { id: 'ALL', label: 'All' },
            { id: 'RATING_CHANGE', label: 'Rating Changes' },
            { id: 'INITIAL_LOAD', label: 'Initial Loads' },
          ].map((btn) => (
            <button
              key={btn.id}
              type="button"
              onClick={() => setFilter(btn.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                filter === btn.id
                  ? 'bg-primary text-white'
                  : 'bg-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              {btn.label}
            </button>
          ))}
        </div>
      </div>

      <div className="divide-y divide-dark-border max-h-[600px] overflow-y-auto">
        {filteredLogs.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">No audit events recorded.</div>
        ) : (
          filteredLogs.map((log, i) => (
            <div
              key={`${log.timestamp}-${log.security_id}-${i}`}
              className="p-4 hover:bg-white/[0.02] transition-colors flex items-start gap-4"
            >
              <div
                className={`mt-0.5 p-2 rounded-lg ${
                  log.event === 'RATING_CHANGE'
                    ? 'bg-amber-500/10 text-amber-400'
                    : 'bg-emerald-500/10 text-emerald-400'
                }`}
              >
                <History size={16} />
              </div>
              <div>
                <p className="text-sm font-medium text-slate-200">{log.message}</p>
                <div className="flex flex-wrap items-center gap-3 mt-1">
                  <span className="text-[11px] text-slate-500">
                    {new Date(log.timestamp).toLocaleString()}
                  </span>
                  <span className="text-[10px] px-2 py-0.5 bg-slate-800 rounded text-slate-300">
                    {log.event.replace('_', ' ')}
                  </span>
                  <span className="text-[10px] text-emerald-400 font-bold">{log.status}</span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}
