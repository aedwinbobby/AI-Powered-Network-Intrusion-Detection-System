import { NavLink, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { HiOutlineViewGrid, HiOutlineShieldExclamation, HiOutlineChartBar, HiOutlineDocumentReport, HiOutlineCog, HiOutlineUsers, HiOutlineInformationCircle, HiOutlineStatusOnline, HiOutlineLogout, HiOutlineBeaker } from 'react-icons/hi';
import { useAuthStore } from '../../store/authStore';

const navItems = [
  { to: '/', icon: HiOutlineViewGrid, label: 'Dashboard' },
  { to: '/live', icon: HiOutlineStatusOnline, label: 'Live Monitor' },
  { to: '/alerts', icon: HiOutlineShieldExclamation, label: 'Alerts' },
  { to: '/analytics', icon: HiOutlineChartBar, label: 'Analytics' },
  { to: '/reports', icon: HiOutlineDocumentReport, label: 'Reports' },
  { to: '/model', icon: HiOutlineBeaker, label: 'Model Performance' },
  { to: '/settings', icon: HiOutlineCog, label: 'Settings' },
  { to: '/users', icon: HiOutlineUsers, label: 'Users', adminOnly: true },
  { to: '/about', icon: HiOutlineInformationCircle, label: 'About' },
];

export default function Sidebar() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => { logout(); navigate('/login'); };

  return (
    <motion.aside
      initial={{ x: -260 }} animate={{ x: 0 }}
      className="fixed left-0 top-0 z-40 h-screen w-[260px] bg-dark-900/80 backdrop-blur-xl border-r border-dark-700/50 flex flex-col"
    >
      {/* Logo */}
      <div className="h-16 flex items-center gap-3 px-5 border-b border-dark-700/50">
        <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-cyber-400 to-cyan-600 flex items-center justify-center">
          <span className="text-dark-950 font-bold text-lg">N</span>
        </div>
        <div>
          <h1 className="text-sm font-bold text-dark-100">NIDS</h1>
          <p className="text-[10px] text-dark-500 tracking-wider uppercase">AI-Powered Security</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {navItems.map((item) => {
          if (item.adminOnly && user?.role !== 'admin') return null;
          return (
            <NavLink
              key={item.to} to={item.to} end={item.to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 group ${
                  isActive
                    ? 'bg-cyber-400/10 text-cyber-400 border border-cyber-400/20'
                    : 'text-dark-400 hover:text-dark-100 hover:bg-dark-800/50'
                }`
              }
            >
              <item.icon className="w-5 h-5 flex-shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* User */}
      <div className="p-3 border-t border-dark-700/50">
        <div className="flex items-center gap-3 px-3 py-2">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyber-400 to-purple-500 flex items-center justify-center text-xs font-bold text-dark-950">
            {user?.username?.[0]?.toUpperCase() || 'A'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-dark-200 truncate">{user?.username}</p>
            <p className="text-xs text-dark-500 capitalize">{user?.role}</p>
          </div>
          <button onClick={handleLogout} className="p-1.5 text-dark-500 hover:text-red-400 transition-colors" title="Logout">
            <HiOutlineLogout className="w-5 h-5" />
          </button>
        </div>
      </div>
    </motion.aside>
  );
}
