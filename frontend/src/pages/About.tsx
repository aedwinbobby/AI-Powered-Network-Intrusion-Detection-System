import GlowCard from '../components/ui/GlowCard';

const techStack = [
  { category: 'Frontend', items: ['React 18', 'TypeScript', 'Tailwind CSS 3', 'Framer Motion', 'Recharts', 'Zustand', 'React Router 6', 'Axios'] },
  { category: 'Backend', items: ['Python 3.11', 'FastAPI', 'Uvicorn', 'SQLAlchemy (async)', 'Pydantic V2'] },
  { category: 'Machine Learning', items: ['Scikit-learn', 'XGBoost', 'Random Forest', 'NSL-KDD Dataset'] },
  { category: 'Infrastructure', items: ['Docker', 'Nginx', 'PostgreSQL/SQLite', 'WebSockets', 'GitHub Actions'] },
];

export default function About() {
  return (
    <div className="space-y-6 animate-fade-in max-w-4xl">
      <div><h1 className="text-2xl font-bold text-dark-100">About NIDS</h1><p className="text-sm text-dark-400">AI-Powered Network Intrusion Detection System</p></div>

      <GlowCard>
        <div className="space-y-4">
          <p className="text-dark-300 leading-relaxed">
            NIDS is an enterprise-grade, AI-powered network intrusion detection system that uses machine learning
            to detect malicious network traffic in real-time. Built with modern technologies, it provides a
            comprehensive Security Operations Center (SOC) dashboard for monitoring, analyzing, and responding to
            cyber threats.
          </p>
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div><span className="text-xs text-dark-400">Version</span><p className="text-sm text-cyber-400 font-mono mt-1">1.0.0</p></div>
            <div><span className="text-xs text-dark-400">License</span><p className="text-sm text-dark-300 mt-1">MIT</p></div>
            <div><span className="text-xs text-dark-400">Dataset</span><p className="text-sm text-dark-300 mt-1">NSL-KDD</p></div>
            <div><span className="text-xs text-dark-400">ML Models</span><p className="text-sm text-dark-300 mt-1">Random Forest, XGBoost, LightGBM, Neural Network</p></div>
          </div>
        </div>
      </GlowCard>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {techStack.map((group) => (
          <GlowCard key={group.category} title={group.category}>
            <div className="flex flex-wrap gap-2">
              {group.items.map((item) => (
                <span key={item} className="px-2.5 py-1 text-xs font-medium text-cyber-400 bg-cyber-400/10 border border-cyber-400/20 rounded-full">{item}</span>
              ))}
            </div>
          </GlowCard>
        ))}
      </div>

      <GlowCard title="🛡️ Key Features">
        <ul className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm text-dark-300">
          {['Real-time threat detection with ML', 'WebSocket live monitoring', 'MITRE ATT&CK mapping', 'Multiple ML model comparison', 'PCAP upload & analysis', 'JWT authentication & RBAC', 'CSV/PDF report export', 'Auto-refreshing dashboard', 'Traffic simulation for demo', 'Docker-ready deployment'].map((f) => (
            <li key={f} className="flex items-center gap-2"><span className="text-cyber-400">✓</span>{f}</li>
          ))}
        </ul>
      </GlowCard>
    </div>
  );
}
