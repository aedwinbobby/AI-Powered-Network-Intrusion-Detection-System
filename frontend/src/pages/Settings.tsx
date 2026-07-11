import GlowCard from '../components/ui/GlowCard';

export default function Settings() {
  return (
    <div className="space-y-6 animate-fade-in">
      <div><h1 className="text-2xl font-bold text-dark-100">Settings</h1><p className="text-sm text-dark-400">System configuration and preferences</p></div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlowCard title="⚙️ General Settings">
          <div className="space-y-4">
            <div><label className="block text-xs text-dark-400 uppercase tracking-wider mb-1.5">Dashboard Refresh Interval</label><select className="input-field text-sm"><option>10 seconds</option><option>30 seconds</option><option>60 seconds</option></select></div>
            <div><label className="block text-xs text-dark-400 uppercase tracking-wider mb-1.5">Alert Sound</label><div className="flex items-center gap-3"><input type="checkbox" defaultChecked className="w-4 h-4 accent-cyber-400" /><span className="text-sm text-dark-300">Enable notification sounds</span></div></div>
            <div><label className="block text-xs text-dark-400 uppercase tracking-wider mb-1.5">Traffic Simulator</label><div className="flex items-center gap-3"><input type="checkbox" defaultChecked className="w-4 h-4 accent-cyber-400" /><span className="text-sm text-dark-300">Generate simulated traffic</span></div></div>
          </div>
        </GlowCard>
        <GlowCard title="🔐 Security Settings">
          <div className="space-y-4">
            <div><label className="block text-xs text-dark-400 uppercase tracking-wider mb-1.5">Session Timeout (minutes)</label><input type="number" defaultValue={1440} className="input-field text-sm" /></div>
            <div><label className="block text-xs text-dark-400 uppercase tracking-wider mb-1.5">API Rate Limit</label><input type="number" defaultValue={100} className="input-field text-sm" /></div>
            <button className="btn-primary text-sm mt-4">Save Settings</button>
          </div>
        </GlowCard>
        <GlowCard title="📡 API Configuration">
          <div className="space-y-3">
            <div><span className="text-xs text-dark-400">Backend URL</span><p className="text-sm text-dark-300 font-mono mt-1">{import.meta.env.VITE_API_URL || 'http://localhost:8000'}</p></div>
            <div><span className="text-xs text-dark-400">WebSocket URL</span><p className="text-sm text-dark-300 font-mono mt-1">{import.meta.env.VITE_WS_URL || 'ws://localhost:8000'}</p></div>
            <div><span className="text-xs text-dark-400">API Documentation</span><p className="text-sm"><a href={`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/docs`} target="_blank" className="text-cyber-400 hover:underline">/docs (Swagger UI)</a></p></div>
          </div>
        </GlowCard>
        <GlowCard title="📊 Model Configuration">
          <div className="space-y-3">
            <div><span className="text-xs text-dark-400">Model Path</span><p className="text-sm text-dark-300 font-mono mt-1">backend/ml/saved_models/best_model.joblib</p></div>
            <div><span className="text-xs text-dark-400">Attack Detection Threshold</span><input type="range" min="0.5" max="0.99" step="0.01" defaultValue="0.7" className="w-full mt-1" /></div>
          </div>
        </GlowCard>
      </div>
    </div>
  );
}
