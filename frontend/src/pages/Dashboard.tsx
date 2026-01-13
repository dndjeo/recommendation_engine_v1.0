import { useQuery } from '@tanstack/react-query';
import { servicesApi, trainingApi, modelsApi } from '../api/client';
import { Layers, Brain, Boxes, Activity } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Dashboard() {
  const { data: servicesData } = useQuery({
    queryKey: ['services'],
    queryFn: () => servicesApi.list(1, 100),
  });

  const { data: trainingData } = useQuery({
    queryKey: ['training-jobs'],
    queryFn: () => trainingApi.list(1, 100),
  });

  const { data: modelsData } = useQuery({
    queryKey: ['models'],
    queryFn: () => modelsApi.list(1, 100),
  });

  const stats = [
    {
      name: '등록된 서비스',
      value: servicesData?.data.total || 0,
      icon: Layers,
      href: '/services',
      color: 'bg-blue-500',
    },
    {
      name: '학습 작업',
      value: trainingData?.data.total || 0,
      icon: Brain,
      href: '/training',
      color: 'bg-green-500',
    },
    {
      name: '학습된 모델',
      value: modelsData?.data.total || 0,
      icon: Boxes,
      href: '/models',
      color: 'bg-purple-500',
    },
    {
      name: '활성 모델',
      value: modelsData?.data.items.filter((m) => m.is_active).length || 0,
      icon: Activity,
      href: '/models',
      color: 'bg-orange-500',
    },
  ];

  const recentJobs = trainingData?.data.items.slice(0, 5) || [];

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">대시보드</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat) => (
          <Link
            key={stat.name}
            to={stat.href}
            className="card hover:shadow-lg transition-shadow"
          >
            <div className="flex items-center">
              <div className={`p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </Link>
        ))}
      </div>

      {/* Recent Training Jobs */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">최근 학습 작업</h2>
        {recentJobs.length === 0 ? (
          <p className="text-gray-500">학습 작업이 없습니다.</p>
        ) : (
          <div className="space-y-3">
            {recentJobs.map((job) => (
              <div
                key={job.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div>
                  <p className="font-medium text-gray-900">{job.algorithm}</p>
                  <p className="text-sm text-gray-500">
                    {new Date(job.created_at).toLocaleString('ko-KR')}
                  </p>
                </div>
                <span
                  className={`badge ${
                    job.status === 'completed'
                      ? 'badge-success'
                      : job.status === 'running'
                      ? 'badge-warning'
                      : job.status === 'failed'
                      ? 'badge-error'
                      : 'badge-info'
                  }`}
                >
                  {job.status}
                </span>
              </div>
            ))}
          </div>
        )}
        <Link
          to="/training"
          className="block mt-4 text-sm text-blue-600 hover:text-blue-800"
        >
          모든 학습 작업 보기 →
        </Link>
      </div>

      {/* Quick Actions */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          to="/services"
          className="p-4 bg-white border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors text-center"
        >
          <Layers className="w-8 h-8 mx-auto text-gray-400 mb-2" />
          <p className="font-medium text-gray-900">새 서비스 등록</p>
          <p className="text-sm text-gray-500">도메인별 추천 서비스 생성</p>
        </Link>
        <Link
          to="/training"
          className="p-4 bg-white border-2 border-dashed border-gray-300 rounded-lg hover:border-green-500 hover:bg-green-50 transition-colors text-center"
        >
          <Brain className="w-8 h-8 mx-auto text-gray-400 mb-2" />
          <p className="font-medium text-gray-900">모델 학습</p>
          <p className="text-sm text-gray-500">추천 알고리즘 학습 시작</p>
        </Link>
        <Link
          to="/recommendations"
          className="p-4 bg-white border-2 border-dashed border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-colors text-center"
        >
          <Activity className="w-8 h-8 mx-auto text-gray-400 mb-2" />
          <p className="font-medium text-gray-900">추천 테스트</p>
          <p className="text-sm text-gray-500">추천 결과 확인 및 테스트</p>
        </Link>
      </div>
    </div>
  );
}
