import { motion } from 'framer-motion';
import type { ReactNode } from 'react';
import { formatNumber } from '../../utils/formatters';

interface Props {
  title: string;
  value: number;
  icon: ReactNode;
  trend?: number;
  color?: string;
  suffix?: string;
}

export default function StatCard({ title, value, icon, trend, color = '#22d3ee', suffix = '' }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
      className="glass-card-hover p-5 relative overflow-hidden"
    >
      <div className="absolute top-0 right-0 w-24 h-24 rounded-full opacity-5" style={{ background: color, filter: 'blur(30px)' }} />
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium text-dark-400 uppercase tracking-wider">{title}</p>
          <p className="text-2xl font-bold mt-1" style={{ color }}>
            {suffix === '%' ? (value * 100).toFixed(1) : formatNumber(value)}{suffix}
          </p>
          {trend !== undefined && (
            <p className={`text-xs mt-1 ${trend >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
              {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}% from last hour
            </p>
          )}
        </div>
        <div className="p-2.5 rounded-lg" style={{ background: `${color}15` }}>
          <div style={{ color }}>{icon}</div>
        </div>
      </div>
    </motion.div>
  );
}
