import { BarChart3, Database, History, LayoutDashboard, ShieldCheck } from 'lucide-react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard size={20} /> },
  { id: 'history', label: 'SCD History', icon: <History size={20} /> },
  { id: 'performance', label: 'Analytics', icon: <BarChart3 size={20} /> },
  { id: 'audit', label: 'Audit Logs', icon: <ShieldCheck size={20} /> },
];

export default function Sidebar({ currentView, onSelectView, isHealthy }) {
  return (
    <aside className="w-64 shrink-0 border-r border-dark-border bg-dark-card/50 backdrop-blur-xl flex flex-col">
      <div className="p-6 flex items-center gap-3">
        <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center shadow-lg shadow-primary/20">
          <Database className="text-white w-6 h-6" />
        </div>
        <div>
          <h1 className="font-bold text-lg leading-tight text-slate-100">Data Mart</h1>
          <p className="text-[10px] text-primary-light uppercase tracking-widest font-semibold">
            Credit Insights
          </p>
        </div>
      </div>

      <nav className="flex-1 px-4 py-4 space-y-2">
        {NAV_ITEMS.map(({ id, label, icon }) => {
          const active = currentView === id;
          return (
            <button
              key={id}
              type="button"
              onClick={() => onSelectView(id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl cursor-pointer transition-all text-left ${
                active
                  ? 'bg-primary text-white shadow-lg shadow-primary/30 translate-x-1'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/80'
              }`}
            >
              {icon}
              <span className="text-sm font-medium">{label}</span>
            </button>
          );
        })}
      </nav>

      <div className="p-4 mt-auto border-t border-dark-border">
        <div className="bg-primary/10 border border-primary/20 rounded-xl p-4">
          <h4 className="text-xs font-semibold text-primary-light mb-1">API Status</h4>
          <div className="flex items-center gap-2">
            <div
              className={`w-2 h-2 rounded-full ${
                isHealthy ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'
              }`}
            />
            <span className="text-xs text-slate-300">
              {isHealthy ? 'Connected & Healthy' : 'Backend Offline'}
            </span>
          </div>
        </div>
      </div>
    </aside>
  );
}
