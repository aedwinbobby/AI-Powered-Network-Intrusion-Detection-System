import { create } from 'zustand';
import type { Alert } from '../types/alert';

interface AlertState {
  alerts: Alert[];
  unreadCount: number;
  addAlert: (alert: Alert) => void;
  setAlerts: (alerts: Alert[]) => void;
  clearAlerts: () => void;
  markRead: () => void;
}

export const useAlertStore = create<AlertState>((set) => ({
  alerts: [],
  unreadCount: 0,
  addAlert: (alert) =>
    set((state) => ({
      alerts: [alert, ...state.alerts].slice(0, 100),
      unreadCount: state.unreadCount + 1,
    })),
  setAlerts: (alerts) => set({ alerts }),
  clearAlerts: () => set({ alerts: [], unreadCount: 0 }),
  markRead: () => set({ unreadCount: 0 }),
}));
