import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import Header from './Header';
import { useWebSocket } from '../../hooks/useWebSocket';

export default function MainLayout() {
  useWebSocket();

  return (
    <div className="min-h-screen dark">
      <Sidebar />
      <div className="ml-[260px] flex flex-col min-h-screen">
        <Header />
        <main className="flex-1 p-6 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
