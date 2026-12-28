import { useCallback, useEffect, useMemo, useState } from 'react';
import AuditLogsView from './components/AuditLogsView';
import Header from './components/Header';
import PerformanceView from './components/PerformanceView';
import RatingTrendChart from './components/RatingTrendChart';
import ScdHistoryTable from './components/ScdHistoryTable';
import SecuritiesRegistry from './components/SecuritiesRegistry';
import Sidebar from './components/Sidebar';
import StatCards from './components/StatCards';
import Toast from './components/Toast';
import { api } from './services/api';

export default function App() {
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [securities, setSecurities] = useState([]);
  const [selectedSecurity, setSelectedSecurity] = useState(null);
  const [history, setHistory] = useState([]);
  const [logs, setLogs] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isSyncing, setIsSyncing] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [isHealthy, setIsHealthy] = useState(true);
  const [currentView, setCurrentView] = useState('dashboard');
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, type = 'success') => {
    setToast({ message, type });
  }, []);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(null), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  const handleSecuritySelect = useCallback(async (sec) => {
    setSelectedSecurity(sec);
    try {
      const hist = await api.getSecurityHistory(sec.security_id);
      setHistory(hist);
    } catch (err) {
      console.error('Failed to fetch history:', err);
      setHistory([]);
    }
  }, []);

  const loadDashboardData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [healthData, statsData, securitiesData, logsData, analyticsData] = await Promise.all([
        api.getHealth(),
        api.getStats(),
        api.getSecurities(),
        api.getLogs(),
        api.getAnalytics(),
      ]);

      setIsHealthy(healthData?.status === 'healthy');
      setStats(statsData);
      setSecurities(securitiesData);
      setLogs(logsData);
      setAnalytics(analyticsData);

      if (securitiesData.length > 0) {
        const target =
          (selectedSecurity &&
            securitiesData.find((s) => s.security_id === selectedSecurity.security_id)) ||
          securitiesData[0];
        await handleSecuritySelect(target);
      } else {
        setSelectedSecurity(null);
        setHistory([]);
      }
    } catch (err) {
      console.error('Initialization failed:', err);
      setIsHealthy(false);
      showToast('Unable to reach backend API. Ensure FastAPI is running.', 'error');
    } finally {
      setIsLoading(false);
    }
  }, [handleSecuritySelect, selectedSecurity, showToast]);

  useEffect(() => {
    let active = true;
    const bootstrap = async () => {
      try {
        const [healthData, statsData, securitiesData, logsData, analyticsData] = await Promise.all([
          api.getHealth(),
          api.getStats(),
          api.getSecurities(),
          api.getLogs(),
          api.getAnalytics(),
        ]);
        if (!active) return;

        setIsHealthy(healthData?.status === 'healthy');
        setStats(statsData);
        setSecurities(securitiesData);
        setLogs(logsData);
        setAnalytics(analyticsData);

        if (securitiesData.length > 0) {
          setSelectedSecurity(securitiesData[0]);
          const hist = await api.getSecurityHistory(securitiesData[0].security_id);
          if (active) setHistory(hist);
        }
      } catch (err) {
        if (!active) return;
        console.error('Initialization failed:', err);
        setIsHealthy(false);
        showToast('Unable to reach backend API. Ensure FastAPI is running.', 'error');
      } finally {
        if (active) setIsLoading(false);
      }
    };
    bootstrap();
    return () => {
      active = false;
    };
  }, [showToast]);

  const filteredSecurities = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    if (!query) return securities;
    return securities.filter(
      (sec) =>
        sec.security_id.toLowerCase().includes(query) ||
        sec.exchange_code.toLowerCase().includes(query)
    );
  }, [securities, searchQuery]);

  const handleSync = async () => {
    setIsSyncing(true);
    try {
      const result = await api.syncETL();
      await loadDashboardData();
      showToast(
        `ETL synced: ${result.records_inserted} inserted, ${result.records_updated} updated (${result.duration_ms} ms).`
      );
    } catch (err) {
      console.error('Sync failed:', err);
      showToast(`ETL sync failed: ${err.response?.data?.detail || err.message}`, 'error');
    } finally {
      setIsSyncing(false);
    }
  };

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await api.downloadExport();
      showToast('Excel report downloaded.');
    } catch (err) {
      console.error('Export failed:', err);
      showToast('Failed to export Excel report.', 'error');
    } finally {
      setIsExporting(false);
    }
  };

  const handleInspectSecurity = async (securityId) => {
    const match = securities.find((s) => s.security_id === securityId);
    if (match) {
      await handleSecuritySelect(match);
      setCurrentView('history');
    }
  };

  return (
    <div className="flex min-h-screen bg-dark-bg text-slate-100">
      <Sidebar currentView={currentView} onSelectView={setCurrentView} isHealthy={isHealthy} />

      <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
        <Header
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          onSync={handleSync}
          onExport={handleExport}
          isSyncing={isSyncing}
          isExporting={isExporting}
        />

        {isLoading && !stats ? (
          <div className="bg-dark-card rounded-2xl border border-dark-border p-12 text-center text-slate-400">
            Loading Credit Rating Data Mart...
          </div>
        ) : (
          <>
            {currentView === 'dashboard' && (
              <>
                <StatCards stats={stats} />
                <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  <RatingTrendChart selectedSecurity={selectedSecurity} history={history} />
                  <SecuritiesRegistry
                    securities={filteredSecurities}
                    selectedSecurity={selectedSecurity}
                    onSelectSecurity={handleSecuritySelect}
                  />
                </section>
              </>
            )}

            {currentView === 'history' && (
              <ScdHistoryTable
                securities={filteredSecurities}
                selectedSecurity={selectedSecurity}
                onSelectSecurity={handleSecuritySelect}
                history={history}
              />
            )}

            {currentView === 'performance' && (
              <PerformanceView analytics={analytics} onInspectSecurity={handleInspectSecurity} />
            )}

            {currentView === 'audit' && <AuditLogsView logs={logs} />}
          </>
        )}
      </main>

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </div>
  );
}
