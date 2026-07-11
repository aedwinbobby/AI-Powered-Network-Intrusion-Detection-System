import { useEffect, useState } from 'react';
import { HiOutlineGlobeAlt, HiOutlineStatusOnline, HiOutlineShieldExclamation, HiOutlineExclamation, HiOutlineChip, HiOutlineCheckCircle } from 'react-icons/hi';
import StatCard from '../components/ui/StatCard';
import GlowCard from '../components/ui/GlowCard';
import ThreatTimeline from '../components/charts/ThreatTimeline';
import TrafficVolume from '../components/charts/TrafficVolume';
import ProtocolDistribution from '../components/charts/ProtocolDistribution';
import AttackDistribution from '../components/charts/AttackDistribution';
import { statsService } from '../services/statsService';
import { alertService } from '../services/alertService';
import { severityBadgeClass, formatDate } from '../utils/formatters';
import type { StatisticsResponse } from '../types/statistics';
import type { Alert } from '../types/alert';

export default function Dashboard() {
  const [stats, setStats] = useState<StatisticsResponse | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);

  const fetchData = async () => {
    try {
      const [s, a] = await Promise.all([
        statsService.getStatistics(),
        alertService.getAlerts({ limit: 8 }),
      ]);
      setStats(s);
      setRecentAlerts(a.alerts);
    } catch (e) {
      console.error('Dashboard fetch error:', e);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, []);

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-cyber-400 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const { dashboard: d } = stats;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-dark-100">Security Dashboard</h1>
          <p className="text-sm text-dark-400 mt-0.5">Real-time network threat monitoring</p>
        </div>
        <div className="flex items-center gap-2 text-xs text-dark-500">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          Auto-refreshing every 10s
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <StatCard title="Total Traffic" value={d.total_traffic} icon={<HiOutlineGlobeAlt className="w-5 h-5" />} color="#22d3ee" trend={12} />
        <StatCard title="Active Conn." value={d.active_connections} icon={<HiOutlineStatusOnline className="w-5 h-5" />} color="#a78bfa" trend={5} />
        <StatCard title="Threats Today" value={d.threats_today} icon={<HiOutlineShieldExclamation className="w-5 h-5" />} color="#ef4444" trend={-8} />
        <StatCard title="High Risk" value={d.high_risk_alerts} icon={<HiOutlineExclamation className="w-5 h-5" />} color="#f97316" />
        <StatCard title="AI Confidence" value={d.ai_confidence} icon={<HiOutlineChip className="w-5 h-5" />} color="#06b6d4" suffix="%" />
        <StatCard title="Accuracy" value={d.detection_accuracy} icon={<HiOutlineCheckCircle className="w-5 h-5" />} color="#22c55e" suffix="%" />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlowCard title="🔴 Threat Timeline (24h)"><ThreatTimeline data={stats.threat_timeline} /></GlowCard>
        <GlowCard title="📊 Traffic Volume (24h)"><TrafficVolume data={stats.hourly_rate} /></GlowCard>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlowCard title="🔗 Protocol Distribution"><ProtocolDistribution data={stats.protocol_distribution} /></GlowCard>
        <GlowCard title="⚔️ Attack Distribution"><AttackDistribution data={stats.attack_distribution} /></GlowCard>
      </div>

      {/* Recent Alerts Table */}
      <GlowCard title="🚨 Recent Alerts">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-dark-400 text-xs uppercase tracking-wider border-b border-dark-700/50">
                <th className="text-left py-3 px-3">Severity</th>
                <th className="text-left py-3 px-3">Attack Type</th>
                <th className="text-left py-3 px-3">Source IP</th>
                <th className="text-left py-3 px-3">Confidence</th>
                <th className="text-left py-3 px-3">Time</th>
              </tr>
            </thead>
            <tbody>
              {recentAlerts.map((alert) => (
                <tr key={alert.id} className="border-b border-dark-800/50 hover:bg-dark-800/30 transition-colors">
                  <td className="py-2.5 px-3"><span className={severityBadgeClass[alert.severity]}>{alert.severity}</span></td>
                  <td className="py-2.5 px-3 text-dark-200 font-medium">{alert.attack_type}</td>
                  <td className="py-2.5 px-3 text-dark-400 font-mono text-xs">{alert.source_ip || 'N/A'}</td>
                  <td className="py-2.5 px-3 text-dark-300">{(alert.confidence * 100).toFixed(1)}%</td>
                  <td className="py-2.5 px-3 text-dark-500 text-xs">{formatDate(alert.timestamp)}</td>
                </tr>
              ))}
              {recentAlerts.length === 0 && (
                <tr><td colSpan={5} className="py-8 text-center text-dark-500">No alerts yet. The system is monitoring...</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </GlowCard>
    </div>
  );
}
