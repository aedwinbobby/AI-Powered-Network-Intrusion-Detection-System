import { useEffect, useState } from 'react';
import GlowCard from '../components/ui/GlowCard';
import { alertService } from '../services/alertService';
import { severityBadgeClass, formatDate } from '../utils/formatters';
import { exportCSV, exportPDF } from '../utils/exportUtils';
import type { AlertsResponse } from '../types/alert';

export default function Alerts() {
  const [data, setData] = useState<AlertsResponse | null>(null);
  const [page, setPage] = useState(1);
  const [severity, setSeverity] = useState('');
  const [search, setSearch] = useState('');

  const fetchAlerts = async () => {
    const params: Record<string, any> = { page, limit: 15 };
    if (severity) params.severity = severity;
    if (search) params.search = search;
    const res = await alertService.getAlerts(params);
    setData(res);
  };

  useEffect(() => { fetchAlerts(); }, [page, severity]);

  const handleSearch = () => { setPage(1); fetchAlerts(); };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-dark-100">Alerts</h1>
          <p className="text-sm text-dark-400">All detected threats and security events</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => data && exportCSV(data.alerts as any, 'nids_alerts')} className="btn-ghost text-xs">Export CSV</button>
          <button onClick={() => data && exportPDF(data.alerts as any, 'nids_alerts', 'NIDS Alert Report')} className="btn-ghost text-xs">Export PDF</button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4">
        <input type="text" placeholder="Search by IP, attack type..." value={search} onChange={(e) => setSearch(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && handleSearch()} className="input-field max-w-xs text-sm" />
        <select value={severity} onChange={(e) => { setSeverity(e.target.value); setPage(1); }} className="input-field max-w-[160px] text-sm">
          <option value="">All Severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <button onClick={handleSearch} className="btn-primary text-sm">Search</button>
      </div>

      {/* Table */}
      <GlowCard>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-dark-400 text-xs uppercase tracking-wider border-b border-dark-700/50">
                <th className="text-left py-3 px-3">ID</th>
                <th className="text-left py-3 px-3">Severity</th>
                <th className="text-left py-3 px-3">Attack Type</th>
                <th className="text-left py-3 px-3">Source IP</th>
                <th className="text-left py-3 px-3">Dest IP</th>
                <th className="text-left py-3 px-3">Protocol</th>
                <th className="text-left py-3 px-3">Confidence</th>
                <th className="text-left py-3 px-3">MITRE</th>
                <th className="text-left py-3 px-3">Time</th>
              </tr>
            </thead>
            <tbody>
              {data?.alerts.map((a) => (
                <tr key={a.id} className="border-b border-dark-800/50 hover:bg-dark-800/30 transition-colors">
                  <td className="py-2.5 px-3 text-dark-500">#{a.id}</td>
                  <td className="py-2.5 px-3"><span className={severityBadgeClass[a.severity]}>{a.severity}</span></td>
                  <td className="py-2.5 px-3 text-dark-200 font-medium">{a.attack_type}</td>
                  <td className="py-2.5 px-3 text-dark-400 font-mono text-xs">{a.source_ip || 'N/A'}</td>
                  <td className="py-2.5 px-3 text-dark-400 font-mono text-xs">{a.dest_ip || 'N/A'}</td>
                  <td className="py-2.5 px-3 text-dark-400 uppercase text-xs">{a.protocol || '-'}</td>
                  <td className="py-2.5 px-3 text-dark-300">{(a.confidence * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-dark-400 text-xs">{a.mitre_technique || '-'}</td>
                  <td className="py-2.5 px-3 text-dark-500 text-xs">{formatDate(a.timestamp)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {data && data.total_pages > 1 && (
          <div className="flex items-center justify-between mt-4 pt-4 border-t border-dark-700/50">
            <span className="text-xs text-dark-500">Showing page {data.page} of {data.total_pages} ({data.total} total)</span>
            <div className="flex gap-2">
              <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page <= 1} className="btn-ghost text-xs disabled:opacity-30">Previous</button>
              <button onClick={() => setPage(Math.min(data.total_pages, page + 1))} disabled={page >= data.total_pages} className="btn-ghost text-xs disabled:opacity-30">Next</button>
            </div>
          </div>
        )}
      </GlowCard>
    </div>
  );
}
