import { create } from 'zustand';
import type { Service } from '../types';

interface AppState {
  // Selected service
  selectedService: Service | null;
  setSelectedService: (service: Service | null) => void;

  // Sidebar state
  sidebarOpen: boolean;
  toggleSidebar: () => void;

  // Notification
  notification: {
    type: 'success' | 'error' | 'info';
    message: string;
  } | null;
  showNotification: (type: 'success' | 'error' | 'info', message: string) => void;
  clearNotification: () => void;
}

export const useStore = create<AppState>((set) => ({
  selectedService: null,
  setSelectedService: (service) => set({ selectedService: service }),

  sidebarOpen: true,
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  notification: null,
  showNotification: (type, message) => {
    set({ notification: { type, message } });
    setTimeout(() => {
      set({ notification: null });
    }, 5000);
  },
  clearNotification: () => set({ notification: null }),
}));
