import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import type { HourlyRate } from '../../types/statistics';

interface Props { data: HourlyRate[]; }

export default function TrafficVolume({ data }: Props) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(51,65,85,0.3)" />
        <XAxis dataKey="hour" tick={{ fontSize: 11, fill: '#94a3b8' }} tickFormatter={(v) => `${v}:00`} />
        <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
        <Tooltip contentStyle={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(34,211,238,0.2)', borderRadius: 8 }} />
        <Legend />
        <Bar dataKey="normal" stackId="a" fill="#22d3ee" radius={[0, 0, 0, 0]} name="Normal" />
        <Bar dataKey="attack" stackId="a" fill="#ef4444" radius={[4, 4, 0, 0]} name="Attack" />
      </BarChart>
    </ResponsiveContainer>
  );
}
