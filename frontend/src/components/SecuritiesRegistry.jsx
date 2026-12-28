import { AlertTriangle, ChevronRight } from 'lucide-react';
import { getRatingBadgeClass } from '../utils/ratings';

export default function SecuritiesRegistry({
  securities,
  selectedSecurity,
  onSelectSecurity,
}) {
  return (
    <div className="bg-dark-card rounded-2xl border border-dark-border p-6 shadow-xl flex flex-col">
      <div className="flex justify-between items-center mb-4">
        <h3 className="font-bold text-lg text-slate-100">Securities Registry</h3>
        <span className="text-xs text-slate-400">{securities.length} listed</span>
      </div>

      <div className="space-y-3 overflow-y-auto max-h-[380px] flex-1 pr-1">
        {securities.length === 0 ? (
          <div className="text-center py-10 text-sm text-slate-500">
            No matching securities found.
          </div>
        ) : (
          securities.map((sec) => {
            const isSelected = selectedSecurity?.security_id === sec.security_id;
            const hasAnomaly = (sec.divergence_score ?? 0) >= 5;

            return (
              <button
                key={sec.security_id}
                type="button"
                onClick={() => onSelectSecurity(sec)}
                className={`w-full text-left p-4 rounded-xl cursor-pointer transition-all border ${
                  isSelected
                    ? 'bg-primary/10 border-primary shadow-lg'
                    : 'bg-dark-bg/50 border-dark-border hover:border-primary/50'
                }`}
              >
                <div className="flex justify-between items-center mb-2">
                  <div className="flex items-center gap-2">
                    <p className="font-bold text-sm text-slate-100">{sec.security_id}</p>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                      {sec.exchange_code}
                    </span>
                    {hasAnomaly && (
                      <span
                        title={`Divergence spread: ${sec.divergence_score} tiers`}
                        className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-400 font-semibold"
                      >
                        <AlertTriangle className="w-3 h-3" />
                        Spread {sec.divergence_score}
                      </span>
                    )}
                  </div>
                  <ChevronRight
                    size={16}
                    className={isSelected ? 'text-primary' : 'text-slate-600'}
                  />
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {sec.current_ratings?.map((r) => (
                    <span
                      key={`${r.vendor_code}-${r.rating_type}`}
                      className={`text-[10px] px-2 py-0.5 rounded border font-mono ${getRatingBadgeClass(
                        r.rating_rank
                      )}`}
                    >
                      {r.vendor_code}: {r.rating_code}
                    </span>
                  ))}
                </div>
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
