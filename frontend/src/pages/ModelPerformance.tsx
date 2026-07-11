import { useEffect, useState } from 'react';
import GlowCard from '../components/ui/GlowCard';
import { statsService } from '../services/statsService';

export default function ModelPerformance() {
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => { statsService.getMetrics().then(setMetrics).catch(console.error); }, []);

  if (!metrics || metrics.error) {
    return (
      <div className="space-y-6 animate-fade-in">
        <div><h1 className="text-2xl font-bold text-dark-100">Model Performance</h1></div>
        <GlowCard><p className="text-dark-400 text-center py-12">{metrics?.error || 'Loading metrics...'}</p></GlowCard>
      </div>
    );
  }

  const m = metrics.metrics || {};
  const report = metrics.classification_report || {};

  return (
    <div className="space-y-6 animate-fade-in">
      <div><h1 className="text-2xl font-bold text-dark-100">Model Performance</h1><p className="text-sm text-dark-400">ML model evaluation metrics and analysis</p></div>

      {/* Model Info */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Model', value: metrics.model_name, color: '#22d3ee' },
          { label: 'Accuracy', value: `${((m.accuracy || 0) * 100).toFixed(2)}%`, color: '#22c55e' },
          { label: 'Precision', value: `${((m.precision || 0) * 100).toFixed(2)}%`, color: '#a78bfa' },
          { label: 'Recall', value: `${((m.recall || 0) * 100).toFixed(2)}%`, color: '#f59e0b' },
          { label: 'F1 Score', value: `${((m.f1_score || 0) * 100).toFixed(2)}%`, color: '#ec4899' },
        ].map((item) => (
          <GlowCard key={item.label}>
            <div className="text-center">
              <p className="text-xs text-dark-400 uppercase tracking-wider">{item.label}</p>
              <p className="text-xl font-bold mt-1" style={{ color: item.color }}>{item.value}</p>
            </div>
          </GlowCard>
        ))}
      </div>

      {/* Classification Report */}
      <GlowCard title="📋 Per-Class Performance">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="text-dark-400 text-xs uppercase tracking-wider border-b border-dark-700/50">
              <th className="text-left py-3 px-3">Class</th><th className="text-left py-3 px-3">Precision</th>
              <th className="text-left py-3 px-3">Recall</th><th className="text-left py-3 px-3">F1-Score</th>
              <th className="text-left py-3 px-3">Support</th>
            </tr></thead>
            <tbody>
              {Object.entries(report).filter(([k]) => !['accuracy', 'macro avg', 'weighted avg'].includes(k)).map(([cls, vals]: [string, any]) => (
                <tr key={cls} className="border-b border-dark-800/50 hover:bg-dark-800/30">
                  <td className="py-2.5 px-3 text-dark-200 font-medium">{cls}</td>
                  <td className="py-2.5 px-3 text-dark-300">{(vals.precision * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-dark-300">{(vals.recall * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-cyber-400 font-medium">{(vals['f1-score'] * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-dark-400">{vals.support}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlowCard>

      {/* Visual Evaluation Plots */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <GlowCard title="📊 Confusion Matrix">
          <div className="flex justify-center p-4 bg-dark-900/30 rounded-lg border border-dark-800">
            <img 
              src={`http://localhost:8000/static/confusion_matrix_${metrics.model_name.toLowerCase().replace(' ', '_')}.png`} 
              alt="Confusion Matrix" 
              className="max-h-[350px] object-contain rounded"
              onError={(e) => {
                (e.target as HTMLElement).style.display = 'none';
              }}
            />
          </div>
        </GlowCard>
        <GlowCard title="📈 ROC Curve">
          <div className="flex justify-center p-4 bg-dark-900/30 rounded-lg border border-dark-800">
            <img 
              src={`http://localhost:8000/static/roc_curve_${metrics.model_name.toLowerCase().replace(' ', '_')}.png`} 
              alt="ROC Curve" 
              className="max-h-[350px] object-contain rounded"
              onError={(e) => {
                (e.target as HTMLElement).style.display = 'none';
              }}
            />
          </div>
        </GlowCard>
      </div>

      {/* Feature Importance Plot */}
      <GlowCard title="🔑 Feature Importance">
        <div className="flex justify-center p-4 bg-dark-900/30 rounded-lg border border-dark-800">
          <img 
            src="http://localhost:8000/static/feature_importance.png" 
            alt="Feature Importance" 
            className="max-h-[400px] object-contain rounded"
            onError={(e) => {
              (e.target as HTMLElement).style.display = 'none';
            }}
          />
        </div>
      </GlowCard>
    </div>
  );
}
