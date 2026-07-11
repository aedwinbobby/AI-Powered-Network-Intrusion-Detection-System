import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import type { TimeSeriesPoint } from '../../types/statistics';

interface Props { data: TimeSeriesPoint[]; }

export default function ThreatTimeline({ data }: Props) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={data}>
        <defs>
          <linearGradient id="threatGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
            <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(51,65,85,0.3)" />
        <XAxis dataKey="timestamp" tick={{ fontSize: 11, fill: '#94a3b8' }} />
        <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
        <Tooltip contentStyle={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(34,211,238,0.2)', borderRadius: 8 }} />
        <Area type="monotone" dataKey="value" stroke="#ef4444" fillOpacity={1} fill="url(#threatGrad)" strokeWidth={2} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
