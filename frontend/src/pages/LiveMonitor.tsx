import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import GlowCard from '../components/ui/GlowCard';
import { useAlertStore } from '../store/alertStore';
import { severityBadgeClass } from '../utils/formatters';
import { statsService } from '../services/statsService';

interface TrafficEvent { prediction: string; attack_type: string; confidence: number; source_ip: string; dest_ip: string; protocol: string; timestamp: string; }

export default function LiveMonitor() {
  const alerts = useAlertStore((s) => s.alerts);
  const [events, setEvents] = useState<TrafficEvent[]>([]);
  const [health, setHealth] = useState<any>(null);

  useEffect(() => {
    statsService.getHealth().then(setHealth).catch(() => {});
    const interval = setInterval(() => { statsService.getHealth().then(setHealth).catch(() => {}); }, 15000);
    return () => clearInterval(interval);
  }, []);

  // Build events from WebSocket alerts
  useEffect(() => {
    const latest = alerts.slice(0, 30).map((a) => ({
      prediction: 'Attack', attack_type: a.attack_type, confidence: a.confidence,
      source_ip: a.source_ip || 'Unknown', dest_ip: a.dest_ip || 'Unknown',
      protocol: a.protocol || 'tcp', timestamp: a.timestamp,
    }));
    setEvents(latest);
  }, [alerts]);

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-dark-100">Live Monitor</h1>
          <p className="text-sm text-dark-400">Real-time network traffic analysis</p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-red-500/10 border border-red-500/20">
          <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
          <span className="text-xs font-medium text-red-400">LIVE</span>
        </div>
      </div>

      {/* Health Status */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <GlowCard><div className="text-center"><p className="text-xs text-dark-400 uppercase">Status</p><p className="text-lg font-bold text-emerald-400 mt-1">{health?.status || '...'}</p></div></GlowCard>
        <GlowCard><div className="text-center"><p className="text-xs text-dark-400 uppercase">Model</p><p className="text-lg font-bold text-cyber-400 mt-1">{health?.model_name || 'Loading...'}</p></div></GlowCard>
        <GlowCard><div className="text-center"><p className="text-xs text-dark-400 uppercase">WS Clients</p><p className="text-lg font-bold text-purple-400 mt-1">{health?.websocket_clients ?? 0}</p></div></GlowCard>
        <GlowCard><div className="text-center"><p className="text-xs text-dark-400 uppercase">Model Loaded</p><p className="text-lg font-bold mt-1">{health?.model_loaded ? <span className="text-emerald-400">✓ Yes</span> : <span className="text-red-400">✗ No</span>}</p></div></GlowCard>
      </div>

      {/* Live Feed */}
      <GlowCard title="🔴 Live Threat Feed">
        <div className="space-y-2 max-h-[500px] overflow-y-auto">
          <AnimatePresence>
            {events.map((ev, i) => (
              <motion.div key={`${ev.timestamp}-${i}`} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.3 }}
                className="flex items-center gap-4 p-3 rounded-lg bg-dark-800/30 border border-dark-700/30 hover:border-red-500/20 transition-colors"
              >
                <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse flex-shrink-0" />
                <span className={`${severityBadgeClass['critical']} flex-shrink-0`}>ATTACK</span>
                <span className="text-sm font-medium text-dark-200 min-w-[100px]">{ev.attack_type}</span>
                <span className="text-xs text-dark-400 font-mono">{ev.source_ip}</span>
                <span className="text-xs text-dark-500">→</span>
                <span className="text-xs text-dark-400 font-mono">{ev.dest_ip}</span>
                <span className="text-xs text-dark-500 uppercase">{ev.protocol}</span>
                <span className="text-xs text-cyber-400 ml-auto">{(ev.confidence * 100).toFixed(1)}%</span>
                <span className="text-xs text-dark-600">{new Date(ev.timestamp).toLocaleTimeString()}</span>
              </motion.div>
            ))}
          </AnimatePresence>
          {events.length === 0 && <p className="text-center text-dark-500 py-12">Waiting for traffic data...</p>}
        </div>
      </GlowCard>
    </div>
  );
}
