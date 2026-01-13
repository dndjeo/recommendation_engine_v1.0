import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { modelsApi } from '../api/client';
import { useStore } from '../stores/useStore';
import Table from '../components/common/Table';
import type { Model } from '../types';
import { CheckCircle, Trash2, AlertCircle } from 'lucide-react';

export default function ModelManage() {
  const queryClient = useQueryClient();
  const { showNotification, selectedService } = useStore();
  const [page, setPage] = useState(1);
  const [selectedModel, setSelectedModel] = useState<Model | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ['models', selectedService?.id, page],
    queryFn: () =>
      modelsApi.list(page, 20, selectedService ? { service_id: selectedService.id } : {}),
  });

  const activateMutation = useMutation({
    mutationFn: modelsApi.activate,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['models'] });
      showNotification('success', '모델이 활성화되었습니다.');
    },
    onError: (error: Error) => {
      showNotification('error', `활성화 실패: ${error.message}`);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: modelsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['models'] });
      showNotification('success', '모델이 삭제되었습니다.');
      setSelectedModel(null);
    },
    onError: (error: Error) => {
      showNotification('error', `삭제 실패: ${error.message}`);
    },
  });

  const handleActivate = (model: Model) => {
    if (confirm(`'${model.algorithm} v${model.version}' 모델을 활성화하시겠습니까?`)) {
      activateMutation.mutate(model.id);
    }
  };

  const handleDelete = (model: Model) => {
    if (confirm(`'${model.algorithm} v${model.version}' 모델을 삭제하시겠습니까?`)) {
      deleteMutation.mutate(model.id);
    }
  };

  const columns = [
    {
      key: 'algorithm',
      header: '알고리즘',
      render: (model: Model) => (
        <div>
          <span className="font-medium">{model.algorithm}</span>
          <span className="ml-2 text-xs text-gray-500">v{model.version}</span>
        </div>
      ),
    },
    {
      key: 'is_active',
      header: '상태',
      render: (model: Model) => (
        <span
          className={`badge ${model.is_active ? 'badge-success' : 'badge-info'}`}
        >
          {model.is_active ? '활성' : '비활성'}
        </span>
      ),
    },
    {
      key: 'metrics',
      header: '성능 지표',
      render: (model: Model) => (
        <div className="text-xs">
          {model.metrics && model.metrics.length > 0 ? (
            <div className="flex flex-wrap gap-1">
              {model.metrics.slice(0, 3).map((metric) => (
                <span key={metric.metric_name} className="badge bg-gray-100 text-gray-600">
                  {metric.metric_name}: {metric.metric_value.toFixed(3)}
                </span>
              ))}
            </div>
          ) : (
            <span className="text-gray-400">-</span>
          )}
        </div>
      ),
    },
    {
      key: 'created_at',
      header: '생성일',
      render: (model: Model) => (
        <span className="text-sm">
          {new Date(model.created_at).toLocaleString('ko-KR')}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '작업',
      render: (model: Model) => (
        <div className="flex space-x-2">
          {!model.is_active && (
            <button
              onClick={() => handleActivate(model)}
              className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-green-600"
              title="활성화"
            >
              <CheckCircle className="w-4 h-4" />
            </button>
          )}
          <button
            onClick={() => handleDelete(model)}
            className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-red-600"
            title="삭제"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">모델 관리</h1>
          {selectedService && (
            <p className="text-sm text-gray-500">{selectedService.name}</p>
          )}
        </div>
      </div>

      {/* Info Card */}
      <div className="card mb-6 bg-blue-50 border border-blue-200">
        <div className="flex items-start">
          <AlertCircle className="w-5 h-5 text-blue-500 mt-0.5 mr-3" />
          <div>
            <h3 className="text-sm font-medium text-blue-800">모델 활성화 안내</h3>
            <p className="text-sm text-blue-600 mt-1">
              같은 서비스와 알고리즘에서 하나의 모델만 활성화할 수 있습니다.
              새 모델을 활성화하면 기존 활성 모델은 자동으로 비활성화됩니다.
            </p>
          </div>
        </div>
      </div>

      {/* Model Detail Modal */}
      {selectedModel && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h2 className="text-lg font-semibold mb-4">모델 상세</h2>
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-gray-500">알고리즘</label>
                <p className="text-gray-900">{selectedModel.algorithm}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-500">버전</label>
                <p className="text-gray-900">{selectedModel.version}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-500">상태</label>
                <p>
                  <span
                    className={`badge ${
                      selectedModel.is_active ? 'badge-success' : 'badge-info'
                    }`}
                  >
                    {selectedModel.is_active ? '활성' : '비활성'}
                  </span>
                </p>
              </div>
              {selectedModel.metrics && selectedModel.metrics.length > 0 && (
                <div>
                  <label className="text-sm font-medium text-gray-500">성능 지표</label>
                  <div className="mt-2 space-y-1">
                    {selectedModel.metrics.map((metric) => (
                      <div
                        key={metric.metric_name}
                        className="flex justify-between text-sm"
                      >
                        <span className="text-gray-600">{metric.metric_name}</span>
                        <span className="font-mono">
                          {metric.metric_value.toFixed(4)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <div>
                <label className="text-sm font-medium text-gray-500">생성일시</label>
                <p className="text-gray-900">
                  {new Date(selectedModel.created_at).toLocaleString('ko-KR')}
                </p>
              </div>
            </div>
            <div className="flex justify-end mt-6">
              <button
                onClick={() => setSelectedModel(null)}
                className="btn btn-secondary"
              >
                닫기
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="card">
        <Table
          columns={columns}
          data={data?.data.items || []}
          keyExtractor={(model) => model.id}
          loading={isLoading}
          emptyMessage="학습된 모델이 없습니다."
          pagination={
            data?.data
              ? {
                  page: data.data.page,
                  size: data.data.size,
                  total: data.data.total,
                  pages: data.data.pages,
                  onPageChange: setPage,
                }
              : undefined
          }
        />
      </div>
    </div>
  );
}
