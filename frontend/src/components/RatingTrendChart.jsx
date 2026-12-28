import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  RANK_TIER_LABELS,
  VENDOR_CONFIG,
  buildMultiVendorChartData,
  getRatingBadgeClass,
} from '../utils/ratings';

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;

  return (
    <div className="bg-slate-900/95 border border-primary/30 rounded-xl p-3 shadow-xl text-xs space-y-1.5">
      <p className="font-semibold text-slate-200 border-b border-slate-800 pb-1">{label}</p>
      {payload.map((entry) => {
        const vendor = entry.dataKey;
        const code = entry.payload?.[`${vendor}_code`];
        return (
          <div key={vendor} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-1.5 text-slate-300">
              <span
                className="w-2 h-2 rounded-full"
                style={{ backgroundColor: entry.color }}
              />
              {vendor}
            </span>
            <span className="font-mono font-bold text-slate-100">
              {code ?? '—'} <span className="text-slate-500 font-normal">(Tier {entry.value})</span>
            </span>
          </div>
        );
      })}
    </div>
  );
}

export default function RatingTrendChart({ selectedSecurity, history }) {
  const chartData = buildMultiVendorChartData(history);

  return (
    <div className="lg:col-span-2 bg-dark-card rounded-2xl border border-dark-border p-6 shadow-xl flex flex-col">
      <div className="flex flex-wrap justify-between items-start gap-4 mb-6">
        <div>
          <h3 className="font-bold text-lg text-slate-100">Multi-Vendor Rating Trajectory</h3>
          <p className="text-xs text-slate-400">
            Higher on chart = stronger credit quality (Tier 1 AAA/Aaa to Tier 22 D/C)
          </p>
        </div>

        {selectedSecurity && (
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs px-2.5 py-1 bg-primary/20 text-primary-light rounded-lg border border-primary/30 font-semibold">
              {selectedSecurity.security_id} · {selectedSecurity.exchange_code}
            </span>
            {selectedSecurity.current_ratings?.map((r) => (
              <span
                key={`${r.vendor_code}-${r.rating_type}`}
                className={`text-[11px] px-2.5 py-1 rounded-lg border font-mono font-semibold ${getRatingBadgeClass(
                  r.rating_rank
                )}`}
              >
                {r.vendor_code}: {r.rating_code}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="h-[340px] w-full">
        {chartData.length === 0 ? (
          <div className="h-full flex items-center justify-center text-sm text-slate-500">
            Select a security to inspect historical vendor ratings.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 10, right: 16, left: 10, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#ffffff0d" vertical={false} />
              <XAxis
                dataKey="dateLabel"
                stroke="#64748b"
                fontSize={11}
                tickLine={false}
                axisLine={false}
              />
              <YAxis
                reversed
                domain={[1, 22]}
                ticks={[1, 4, 7, 10, 13, 16, 19, 22]}
                tickFormatter={(val) => RANK_TIER_LABELS[val] || val}
                stroke="#64748b"
                fontSize={10}
                width={78}
                tickLine={false}
                axisLine={false}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend iconType="circle" wrapperStyle={{ paddingTop: '12px', fontSize: '12px' }} />
              {Object.entries(VENDOR_CONFIG).map(([vendor, cfg]) => (
                <Line
                  key={vendor}
                  type="monotone"
                  dataKey={vendor}
                  name={cfg.label}
                  stroke={cfg.color}
                  strokeWidth={2.5}
                  dot={{ r: 4, strokeWidth: 1.5 }}
                  activeDot={{ r: 6 }}
                  connectNulls
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
