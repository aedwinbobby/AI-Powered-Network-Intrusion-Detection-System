import { HiOutlineBell, HiOutlineSearch } from 'react-icons/hi';
import { useAlertStore } from '../../store/alertStore';

export default function Header() {
  const { unreadCount, markRead } = useAlertStore();

  return (
    <header className="h-16 bg-dark-900/60 backdrop-blur-xl border-b border-dark-700/50 flex items-center justify-between px-6 sticky top-0 z-30">
      <div className="flex items-center gap-4 flex-1">
        <div className="relative max-w-md w-full">
          <HiOutlineSearch className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
          <input type="text" placeholder="Search threats, IPs, alerts..." className="input-field pl-10 py-2 text-sm" />
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-xs font-medium text-emerald-400">System Online</span>
        </div>

        <button
          onClick={markRead}
          className="relative p-2 text-dark-400 hover:text-cyber-400 transition-colors rounded-lg hover:bg-dark-800/50"
        >
          <HiOutlineBell className="w-5 h-5" />
          {unreadCount > 0 && (
            <span className="absolute -top-0.5 -right-0.5 w-5 h-5 bg-red-500 rounded-full text-[10px] font-bold text-white flex items-center justify-center animate-pulse">
              {unreadCount > 9 ? '9+' : unreadCount}
            </span>
          )}
        </button>
      </div>
    </header>
  );
}
