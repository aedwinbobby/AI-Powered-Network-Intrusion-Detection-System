import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import type { DailyTrend } from '../../types/statistics';

interface Props { data: DailyTrend[]; }

export default function DailyTrends({ data }: Props) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(51,65,85,0.3)" />
        <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#94a3b8' }} />
        <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
        <Tooltip contentStyle={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(34,211,238,0.2)', borderRadius: 8 }} />
        <Line type="monotone" dataKey="normal" stroke="#22d3ee" strokeWidth={2} dot={false} name="Normal" />
        <Line type="monotone" dataKey="attack" stroke="#ef4444" strokeWidth={2} dot={false} name="Attack" />
        <Line type="monotone" dataKey="total" stroke="#a78bfa" strokeWidth={2} dot={false} name="Total" strokeDasharray="5 5" />
      </LineChart>
    </ResponsiveContainer>
  );
}
