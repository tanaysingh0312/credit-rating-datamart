import { Download, RefreshCw, Search, X } from 'lucide-react';

export default function Header({
  searchQuery,
  onSearchChange,
  onSync,
  onExport,
  isSyncing,
  isExporting,
}) {
  return (
    <header className="flex flex-col lg:flex-row lg:justify-between lg:items-center gap-4 mb-8">
      <div>
        <h2 className="text-3xl font-bold tracking-tight mb-1 text-slate-100">
          Credit Analytics Dashboard
        </h2>
        <p className="text-sm text-slate-400">
          Multi-vendor SCD Type-2 historical credit rating warehouse
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 w-4 h-4" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Filter Security ID or Exchange..."
            aria-label="Filter Security ID or Exchange"
            className="bg-dark-card border border-dark-border rounded-lg pl-10 pr-8 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all w-64"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => onSearchChange('')}
              aria-label="Clear search"
              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        <button
          type="button"
          onClick={onSync}
          disabled={isSyncing}
          className="bg-primary hover:bg-primary-dark text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 inline-flex items-center gap-2"
        >
          <RefreshCw className={`w-4 h-4 ${isSyncing ? 'animate-spin' : ''}`} />
          {isSyncing ? 'Syncing...' : 'Sync ETL Feeds'}
        </button>

        <button
          type="button"
          onClick={onExport}
          disabled={isExporting}
          className="bg-slate-800 hover:bg-slate-700 text-slate-100 border border-dark-border px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 inline-flex items-center gap-2"
        >
          <Download className="w-4 h-4" />
          {isExporting ? 'Exporting...' : 'Export Excel'}
        </button>
      </div>
    </header>
  );
}
