import { useEffect, useState } from 'react';
import GlowCard from '../components/ui/GlowCard';
import DailyTrends from '../components/charts/DailyTrends';
import AttackDistribution from '../components/charts/AttackDistribution';
import ThreatTimeline from '../components/charts/ThreatTimeline';
import TrafficVolume from '../components/charts/TrafficVolume';
import { statsService } from '../services/statsService';
import type { StatisticsResponse } from '../types/statistics';

export default function Analytics() {
  const [stats, setStats] = useState<StatisticsResponse | null>(null);

  useEffect(() => { statsService.getStatistics().then(setStats).catch(console.error); }, []);

  if (!stats) return <div className="flex items-center justify-center h-64"><div className="w-8 h-8 border-2 border-cyber-400 border-t-transparent rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-6 animate-fade-in">
      <div><h1 className="text-2xl font-bold text-dark-100">Analytics</h1><p className="text-sm text-dark-400">In-depth security analysis and trends</p></div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlowCard title="📈 Daily Detection Trends (7 Days)"><DailyTrends data={stats.daily_trends} /></GlowCard>
        <GlowCard title="⚔️ Attack Type Breakdown"><AttackDistribution data={stats.attack_distribution} /></GlowCard>
        <GlowCard title="🔴 Threat Timeline"><ThreatTimeline data={stats.threat_timeline} /></GlowCard>
        <GlowCard title="📊 Hourly Traffic Volume"><TrafficVolume data={stats.hourly_rate} /></GlowCard>
      </div>
    </div>
  );
}
