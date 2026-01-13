import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Layers,
  Package,
  Users,
  MousePointerClick,
  Brain,
  Boxes,
  Sparkles,
} from 'lucide-react';
import { useStore } from '../../stores/useStore';
import clsx from 'clsx';

const navigation = [
  { name: '대시보드', href: '/', icon: LayoutDashboard },
  { name: '서비스 관리', href: '/services', icon: Layers },
  { name: '아이템 관리', href: '/items', icon: Package },
  { name: '사용자 관리', href: '/users', icon: Users },
  { name: '상호작용', href: '/interactions', icon: MousePointerClick },
  { name: '모델 학습', href: '/training', icon: Brain },
  { name: '모델 관리', href: '/models', icon: Boxes },
  { name: '추천 테스트', href: '/recommendations', icon: Sparkles },
];

export default function Sidebar() {
  const location = useLocation();
  const { selectedService } = useStore();

  return (
    <div className="hidden lg:fixed lg:inset-y-0 lg:flex lg:w-64 lg:flex-col">
      <div className="flex flex-col flex-grow bg-gray-900 overflow-y-auto">
        {/* Logo */}
        <div className="flex items-center h-16 flex-shrink-0 px-4 bg-gray-900">
          <Sparkles className="h-8 w-8 text-blue-400" />
          <span className="ml-2 text-xl font-bold text-white">추천 엔진</span>
        </div>

        {/* Selected Service */}
        {selectedService && (
          <div className="px-4 py-3 bg-gray-800">
            <p className="text-xs text-gray-400">선택된 서비스</p>
            <p className="text-sm font-medium text-white truncate">
              {selectedService.name}
            </p>
          </div>
        )}

        {/* Navigation */}
        <nav className="flex-1 px-2 py-4 space-y-1">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href;
            return (
              <Link
                key={item.name}
                to={item.href}
                className={clsx(
                  'group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors',
                  isActive
                    ? 'bg-gray-800 text-white'
                    : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                )}
              >
                <item.icon
                  className={clsx(
                    'mr-3 h-5 w-5 flex-shrink-0',
                    isActive ? 'text-blue-400' : 'text-gray-400 group-hover:text-gray-300'
                  )}
                />
                {item.name}
              </Link>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="flex-shrink-0 p-4 border-t border-gray-700">
          <p className="text-xs text-gray-400">
            범용 추천서비스 엔진 v1.0
          </p>
        </div>
      </div>
    </div>
  );
}
