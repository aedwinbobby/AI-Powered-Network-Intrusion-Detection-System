import { useEffect, useState } from 'react';
import GlowCard from '../components/ui/GlowCard';
import { statsService } from '../services/statsService';
import { formatDate } from '../utils/formatters';
import { exportCSV, exportPDF } from '../utils/exportUtils';

export default function Reports() {
  const [history, setHistory] = useState<any>(null);
  const [page, setPage] = useState(1);

  useEffect(() => { statsService.getHistory({ page, limit: 20 }).then(setHistory).catch(console.error); }, [page]);

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div><h1 className="text-2xl font-bold text-dark-100">Reports</h1><p className="text-sm text-dark-400">Prediction logs and historical data</p></div>
        <div className="flex gap-2">
          <button onClick={() => history?.logs && exportCSV(history.logs, 'prediction_logs')} className="btn-ghost text-xs">Export CSV</button>
          <button onClick={() => history?.logs && exportPDF(history.logs, 'prediction_logs', 'Prediction History Report')} className="btn-ghost text-xs">Export PDF</button>
        </div>
      </div>

      <GlowCard>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="text-dark-400 text-xs uppercase tracking-wider border-b border-dark-700/50">
              <th className="text-left py-3 px-3">ID</th><th className="text-left py-3 px-3">Prediction</th><th className="text-left py-3 px-3">Attack Type</th>
              <th className="text-left py-3 px-3">Confidence</th><th className="text-left py-3 px-3">Model</th><th className="text-left py-3 px-3">Latency</th>
              <th className="text-left py-3 px-3">Source IP</th><th className="text-left py-3 px-3">Time</th>
            </tr></thead>
            <tbody>
              {history?.logs?.map((l: any) => (
                <tr key={l.id} className="border-b border-dark-800/50 hover:bg-dark-800/30 transition-colors">
                  <td className="py-2.5 px-3 text-dark-500">#{l.id}</td>
                  <td className="py-2.5 px-3"><span className={l.prediction === 'Attack' ? 'text-red-400 font-semibold' : 'text-emerald-400'}>{l.prediction}</span></td>
                  <td className="py-2.5 px-3 text-dark-200">{l.attack_type}</td>
                  <td className="py-2.5 px-3 text-dark-300">{(l.confidence * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-dark-400 text-xs">{l.model_used || '-'}</td>
                  <td className="py-2.5 px-3 text-dark-400 text-xs">{l.inference_time_ms?.toFixed(1)}ms</td>
                  <td className="py-2.5 px-3 text-dark-400 font-mono text-xs">{l.source_ip || '-'}</td>
                  <td className="py-2.5 px-3 text-dark-500 text-xs">{formatDate(l.timestamp)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {history && history.total_pages > 1 && (
          <div className="flex items-center justify-between mt-4 pt-4 border-t border-dark-700/50">
            <span className="text-xs text-dark-500">Page {history.page} of {history.total_pages}</span>
            <div className="flex gap-2">
              <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page <= 1} className="btn-ghost text-xs disabled:opacity-30">Previous</button>
              <button onClick={() => setPage(page + 1)} disabled={page >= history.total_pages} className="btn-ghost text-xs disabled:opacity-30">Next</button>
            </div>
          </div>
        )}
      </GlowCard>
    </div>
  );
}
