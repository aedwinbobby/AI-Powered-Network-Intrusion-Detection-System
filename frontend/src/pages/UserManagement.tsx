import { useEffect, useState } from 'react';
import GlowCard from '../components/ui/GlowCard';
import api from '../services/api';
import type { User } from '../types/auth';
import { formatDate } from '../utils/formatters';

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([]);

  useEffect(() => { api.get('/api/users/').then((r) => setUsers(r.data)).catch(console.error); }, []);

  const updateRole = async (userId: number, role: string) => {
    await api.put(`/api/users/${userId}/role`, { role });
    setUsers((prev) => prev.map((u) => (u.id === userId ? { ...u, role: role as any } : u)));
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div><h1 className="text-2xl font-bold text-dark-100">User Management</h1><p className="text-sm text-dark-400">Manage system users and roles</p></div>
      <GlowCard>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="text-dark-400 text-xs uppercase tracking-wider border-b border-dark-700/50">
              <th className="text-left py-3 px-3">Username</th><th className="text-left py-3 px-3">Email</th>
              <th className="text-left py-3 px-3">Role</th><th className="text-left py-3 px-3">Status</th>
              <th className="text-left py-3 px-3">Created</th><th className="text-left py-3 px-3">Actions</th>
            </tr></thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-dark-800/50 hover:bg-dark-800/30">
                  <td className="py-2.5 px-3 text-dark-200 font-medium">{u.username}</td>
                  <td className="py-2.5 px-3 text-dark-400">{u.email}</td>
                  <td className="py-2.5 px-3">
                    <select value={u.role} onChange={(e) => updateRole(u.id, e.target.value)} className="input-field text-xs py-1 px-2 w-24">
                      <option value="admin">Admin</option><option value="analyst">Analyst</option><option value="viewer">Viewer</option>
                    </select>
                  </td>
                  <td className="py-2.5 px-3">{u.is_active ? <span className="badge-low">Active</span> : <span className="badge-critical">Disabled</span>}</td>
                  <td className="py-2.5 px-3 text-dark-500 text-xs">{formatDate(u.created_at)}</td>
                  <td className="py-2.5 px-3"><button className="btn-ghost text-xs">Edit</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlowCard>
    </div>
  );
}
