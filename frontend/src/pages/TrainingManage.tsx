import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { trainingApi, algorithmsApi, servicesApi } from '../api/client';
import { useStore } from '../stores/useStore';
import Table from '../components/common/Table';
import type { TrainingJob, TrainingJobCreate, Algorithm, Service } from '../types';
import { Plus, RefreshCw, Trash2 } from 'lucide-react';

export default function TrainingManage() {
  const queryClient = useQueryClient();
  const { showNotification, selectedService } = useStore();
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState<TrainingJobCreate>({
    service_id: '',
    algorithm: 'collaborative',
    parameters: {},
  });

  const { data: jobsData, isLoading } = useQuery({
    queryKey: ['training-jobs', selectedService?.id, page],
    queryFn: () =>
      trainingApi.list(page, 20, selectedService ? { service_id: selectedService.id } : {}),
  });

  const { data: algorithmsData } = useQuery({
    queryKey: ['algorithms'],
    queryFn: algorithmsApi.list,
  });

  const { data: servicesData } = useQuery({
    queryKey: ['services-list'],
    queryFn: () => servicesApi.list(1, 100),
  });

  const createMutation = useMutation({
    mutationFn: trainingApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['training-jobs'] });
      showNotification('success', '학습 작업이 시작되었습니다.');
      setShowForm(false);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `학습 시작 실패: ${error.message}`);
    },
  });

  const cancelMutation = useMutation({
    mutationFn: trainingApi.cancel,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['training-jobs'] });
      showNotification('success', '학습 작업이 취소되었습니다.');
    },
    onError: (error: Error) => {
      showNotification('error', `취소 실패: ${error.message}`);
    },
  });

  const resetForm = () => {
    setFormData({
      service_id: selectedService?.id || '',
      algorithm: 'collaborative',
      parameters: {},
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createMutation.mutate(formData);
  };

  const handleCancel = (job: TrainingJob) => {
    if (confirm('학습 작업을 취소하시겠습니까?')) {
      cancelMutation.mutate(job.id);
    }
  };

  const handleRefresh = () => {
    queryClient.invalidateQueries({ queryKey: ['training-jobs'] });
  };

  const algorithms = algorithmsData?.data.algorithms || [];
  const services = servicesData?.data.items || [];

  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      pending: 'badge-info',
      running: 'badge-warning',
      completed: 'badge-success',
      failed: 'badge-error',
    };
    return styles[status] || 'badge-info';
  };

  const columns = [
    {
      key: 'algorithm',
      header: '알고리즘',
      render: (job: TrainingJob) => (
        <span className="font-medium">{job.algorithm}</span>
      ),
    },
    {
      key: 'status',
      header: '상태',
      render: (job: TrainingJob) => (
        <div className="flex items-center space-x-2">
          <span className={`badge ${getStatusBadge(job.status)}`}>
            {job.status}
          </span>
          {job.status === 'running' && (
            <span className="text-xs text-gray-500">{job.progress.toFixed(0)}%</span>
          )}
        </div>
      ),
    },
    {
      key: 'parameters',
      header: '파라미터',
      render: (job: TrainingJob) => (
        <span className="text-xs text-gray-500 font-mono">
          {job.parameters ? JSON.stringify(job.parameters).slice(0, 30) : '-'}
        </span>
      ),
    },
    {
      key: 'created_at',
      header: '생성일시',
      render: (job: TrainingJob) => (
        <span className="text-sm">
          {new Date(job.created_at).toLocaleString('ko-KR')}
        </span>
      ),
    },
    {
      key: 'completed_at',
      header: '완료일시',
      render: (job: TrainingJob) => (
        <span className="text-sm">
          {job.completed_at
            ? new Date(job.completed_at).toLocaleString('ko-KR')
            : '-'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '작업',
      render: (job: TrainingJob) => (
        <div className="flex space-x-2">
          {job.status === 'pending' && (
            <button
              onClick={() => handleCancel(job)}
              className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-red-600"
              title="취소"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">모델 학습</h1>
          {selectedService && (
            <p className="text-sm text-gray-500">{selectedService.name}</p>
          )}
        </div>
        <div className="flex space-x-2">
          <button
            onClick={handleRefresh}
            className="btn btn-secondary flex items-center"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            새로고침
          </button>
          <button
            onClick={() => {
              setShowForm(true);
              resetForm();
            }}
            className="btn btn-primary flex items-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            학습 시작
          </button>
        </div>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h2 className="text-lg font-semibold mb-4">새 학습 작업</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  서비스 *
                </label>
                <select
                  className="input"
                  value={formData.service_id}
                  onChange={(e) =>
                    setFormData({ ...formData, service_id: e.target.value })
                  }
                  required
                >
                  <option value="">서비스 선택</option>
                  {services.map((service: Service) => (
                    <option key={service.id} value={service.id}>
                      {service.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  알고리즘 *
                </label>
                <select
                  className="input"
                  value={formData.algorithm}
                  onChange={(e) =>
                    setFormData({ ...formData, algorithm: e.target.value })
                  }
                  required
                >
                  {algorithms.map((algo: Algorithm) => (
                    <option key={algo.name} value={algo.name}>
                      {algo.name} - {algo.description}
                    </option>
                  ))}
                </select>
              </div>

              {/* Algorithm specific parameters */}
              {formData.algorithm && (
                <div className="p-4 bg-gray-50 rounded-lg">
                  <h3 className="text-sm font-medium text-gray-700 mb-2">
                    알고리즘 파라미터
                  </h3>
                  {algorithms
                    .find((a: Algorithm) => a.name === formData.algorithm)
                    ?.param_schema?.properties &&
                    Object.entries(
                      algorithms.find((a: Algorithm) => a.name === formData.algorithm)!
                        .param_schema.properties as Record<string, Record<string, unknown>>
                    ).map(([key, schema]) => (
                      <div key={key} className="mt-2">
                        <label className="block text-xs text-gray-600 mb-1">
                          {key}
                          <span className="text-gray-400 ml-1">
                            ({(schema as Record<string, unknown>).description as string || ''})
                          </span>
                        </label>
                        {schema.type === 'string' && schema.enum ? (
                          <select
                            className="input text-sm"
                            value={
                              (formData.parameters?.[key] as string) ||
                              (schema.default as string) ||
                              ''
                            }
                            onChange={(e) =>
                              setFormData({
                                ...formData,
                                parameters: {
                                  ...formData.parameters,
                                  [key]: e.target.value,
                                },
                              })
                            }
                          >
                            {(schema.enum as string[]).map((opt) => (
                              <option key={opt} value={opt}>
                                {opt}
                              </option>
                            ))}
                          </select>
                        ) : schema.type === 'integer' || schema.type === 'number' ? (
                          <input
                            type="number"
                            className="input text-sm"
                            value={
                              (formData.parameters?.[key] as number) ??
                              (schema.default as number) ??
                              ''
                            }
                            onChange={(e) =>
                              setFormData({
                                ...formData,
                                parameters: {
                                  ...formData.parameters,
                                  [key]: parseFloat(e.target.value),
                                },
                              })
                            }
                          />
                        ) : schema.type === 'boolean' ? (
                          <input
                            type="checkbox"
                            className="w-4 h-4"
                            checked={
                              (formData.parameters?.[key] as boolean) ??
                              (schema.default as boolean) ??
                              false
                            }
                            onChange={(e) =>
                              setFormData({
                                ...formData,
                                parameters: {
                                  ...formData.parameters,
                                  [key]: e.target.checked,
                                },
                              })
                            }
                          />
                        ) : null}
                      </div>
                    ))}
                </div>
              )}

              <div className="flex justify-end space-x-2 pt-4">
                <button
                  type="button"
                  onClick={() => {
                    setShowForm(false);
                    resetForm();
                  }}
                  className="btn btn-secondary"
                >
                  취소
                </button>
                <button type="submit" className="btn btn-primary">
                  학습 시작
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="card">
        <Table
          columns={columns}
          data={jobsData?.data.items || []}
          keyExtractor={(job) => job.id}
          loading={isLoading}
          emptyMessage="학습 작업이 없습니다."
          pagination={
            jobsData?.data
              ? {
                  page: jobsData.data.page,
                  size: jobsData.data.size,
                  total: jobsData.data.total,
                  pages: jobsData.data.pages,
                  onPageChange: setPage,
                }
              : undefined
          }
        />
      </div>
    </div>
  );
}
