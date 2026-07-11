import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import type { ProtocolDistribution as PD } from '../../types/statistics';
import { PROTOCOL_COLORS } from '../../utils/constants';

interface Props { data: PD[]; }

export default function ProtocolDistribution({ data }: Props) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie data={data} dataKey="count" nameKey="protocol" cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={4} strokeWidth={0}>
          {data.map((entry, i) => (
            <Cell key={i} fill={PROTOCOL_COLORS[entry.protocol.toLowerCase()] || '#64748b'} />
          ))}
        </Pie>
        <Tooltip contentStyle={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(34,211,238,0.2)', borderRadius: 8 }} />
        <Legend formatter={(v) => <span className="text-dark-300 text-xs">{v}</span>} />
      </PieChart>
    </ResponsiveContainer>
  );
}
