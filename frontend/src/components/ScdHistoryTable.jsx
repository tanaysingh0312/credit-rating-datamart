import { ArrowRight } from 'lucide-react';
import { formatShortDate, getRatingBadgeClass } from '../utils/ratings';

export default function ScdHistoryTable({
  securities,
  selectedSecurity,
  onSelectSecurity,
  history,
}) {
  return (
    <section className="bg-dark-card rounded-2xl border border-dark-border overflow-hidden shadow-xl">
      <div className="p-6 border-b border-dark-border flex flex-wrap justify-between items-center gap-4">
        <div>
          <h3 className="font-bold text-lg text-slate-100">SCD Type-2 Audit Trail</h3>
          <p className="text-xs text-slate-400">
            Full effective-dated rating history for {selectedSecurity?.security_id || '—'}
          </p>
        </div>

        <select
          value={selectedSecurity?.security_id || ''}
          onChange={(e) => {
            const match = securities.find((s) => s.security_id === e.target.value);
            if (match) onSelectSecurity(match);
          }}
          aria-label="Select security for SCD history"
          className="bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-primary/50"
        >
          {securities.map((sec) => (
            <option key={sec.security_id} value={sec.security_id}>
              {sec.security_id} ({sec.exchange_code})
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm border-collapse">
          <thead className="bg-dark-bg/80 text-slate-400">
            <tr>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">Vendor</th>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">Type</th>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">Transition</th>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">Start Date</th>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">End Date</th>
              <th className="px-6 py-4 font-semibold uppercase tracking-wider text-[11px]">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-dark-border text-slate-200">
            {history.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-6 py-8 text-center text-slate-500">
                  No historical rating records available.
                </td>
              </tr>
            ) : (
              history.map((h, idx) => (
                <tr key={`${h.vendor_code}-${h.rating_start_date}-${idx}`} className="hover:bg-white/[0.02] transition-colors">
                  <td className="px-6 py-4 text-emerald-400 font-medium">{h.vendor_code}</td>
                  <td className="px-6 py-4 text-slate-300">{h.rating_type}</td>
                  <td className="px-6 py-4">
                    <div className="inline-flex items-center gap-2">
                      {h.previous_rating_code && (
                        <>
                          <span className="bg-slate-800/80 text-slate-400 px-2 py-0.5 rounded font-mono text-xs">
                            {h.previous_rating_code}
                          </span>
                          <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                        </>
                      )}
                      <span
                        className={`px-2 py-0.5 rounded border font-mono text-xs font-semibold ${getRatingBadgeClass(
                          h.rating_rank
                        )}`}
                      >
                        {h.rating_code}
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-slate-300">{formatShortDate(h.rating_start_date)}</td>
                  <td className="px-6 py-4 text-slate-400">{formatShortDate(h.rating_end_date)}</td>
                  <td className="px-6 py-4">
                    {h.rating_end_date ? (
                      <span className="text-[11px] bg-slate-800 text-slate-400 px-2.5 py-1 rounded-full">
                        Expired
                      </span>
                    ) : (
                      <span className="text-[11px] bg-emerald-500/10 text-emerald-400 px-2.5 py-1 rounded-full font-semibold">
                        Active
                      </span>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
