import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { HiOutlineShieldCheck } from 'react-icons/hi';
import { useAuthStore } from '../store/authStore';
import { authService } from '../services/authService';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await authService.login({ username, password });
      login(res.access_token, res.user);
      navigate('/');
    } catch {
      setError('Invalid credentials. Default: admin / admin123');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden bg-dark-950">
      {/* Background effects */}
      <div className="absolute inset-0">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-cyber-400/5 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-500/5 rounded-full blur-3xl" />
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(34,211,238,0.03),transparent_70%)]" />
      </div>

      <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.5 }}
        className="relative z-10 w-full max-w-md"
      >
        <div className="glass-card p-8 glow-border">
          {/* Logo */}
          <div className="flex flex-col items-center mb-8">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-cyber-400 to-cyan-600 flex items-center justify-center mb-4 shadow-lg shadow-cyber-400/20">
              <HiOutlineShieldCheck className="w-8 h-8 text-dark-950" />
            </div>
            <h1 className="text-2xl font-bold text-dark-100">NIDS</h1>
            <p className="text-sm text-dark-400 mt-1">AI-Powered Network Intrusion Detection</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-dark-400 mb-1.5 uppercase tracking-wider">Username</label>
              <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
                className="input-field" placeholder="Enter username" required />
            </div>
            <div>
              <label className="block text-xs font-medium text-dark-400 mb-1.5 uppercase tracking-wider">Password</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-field" placeholder="Enter password" required />
            </div>
            {error && <p className="text-sm text-red-400 bg-red-500/10 p-2.5 rounded-lg border border-red-500/20">{error}</p>}
            <button type="submit" disabled={loading}
              className="w-full btn-primary py-3 text-sm mt-2 disabled:opacity-50"
            >
              {loading ? 'Authenticating...' : 'Sign In to SOC Dashboard'}
            </button>
          </form>

          <p className="text-xs text-dark-500 text-center mt-6">Default credentials: admin / admin123</p>
        </div>
      </motion.div>
    </div>
  );
}
