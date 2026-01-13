import { ReactNode } from 'react';
import Sidebar from './Sidebar';
import { useStore } from '../../stores/useStore';
import { X, CheckCircle, AlertCircle, Info } from 'lucide-react';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const { notification, clearNotification } = useStore();

  const notificationStyles = {
    success: 'bg-green-50 border-green-500 text-green-800',
    error: 'bg-red-50 border-red-500 text-red-800',
    info: 'bg-blue-50 border-blue-500 text-blue-800',
  };

  const NotificationIcon = {
    success: CheckCircle,
    error: AlertCircle,
    info: Info,
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <Sidebar />

      <div className="lg:pl-64">
        <main className="py-6 px-4 sm:px-6 lg:px-8">
          {children}
        </main>
      </div>

      {/* Notification Toast */}
      {notification && (
        <div className="fixed bottom-4 right-4 z-50">
          <div className={`flex items-center p-4 border-l-4 rounded-lg shadow-lg ${notificationStyles[notification.type]}`}>
            {(() => {
              const Icon = NotificationIcon[notification.type];
              return <Icon className="w-5 h-5 mr-3" />;
            })()}
            <span className="flex-1">{notification.message}</span>
            <button
              onClick={clearNotification}
              className="ml-4 hover:opacity-70"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
