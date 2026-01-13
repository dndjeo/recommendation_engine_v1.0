import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { servicesApi } from '../api/client';
import { useStore } from '../stores/useStore';
import Table from '../components/common/Table';
import type { Service, ServiceCreate } from '../types';
import { Plus, Edit, Trash2, Check } from 'lucide-react';

export default function ServiceManage() {
  const queryClient = useQueryClient();
  const { showNotification, setSelectedService, selectedService } = useStore();
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [editingService, setEditingService] = useState<Service | null>(null);
  const [formData, setFormData] = useState<ServiceCreate>({
    name: '',
    code: '',
    description: '',
    item_label: '아이템',
    user_label: '사용자',
  });

  const { data, isLoading } = useQuery({
    queryKey: ['services', page],
    queryFn: () => servicesApi.list(page, 20),
  });

  const createMutation = useMutation({
    mutationFn: servicesApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] });
      showNotification('success', '서비스가 생성되었습니다.');
      setShowForm(false);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `생성 실패: ${error.message}`);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<ServiceCreate> }) =>
      servicesApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] });
      showNotification('success', '서비스가 수정되었습니다.');
      setEditingService(null);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `수정 실패: ${error.message}`);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: servicesApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] });
      showNotification('success', '서비스가 삭제되었습니다.');
    },
    onError: (error: Error) => {
      showNotification('error', `삭제 실패: ${error.message}`);
    },
  });

  const resetForm = () => {
    setFormData({
      name: '',
      code: '',
      description: '',
      item_label: '아이템',
      user_label: '사용자',
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingService) {
      updateMutation.mutate({ id: editingService.id, data: formData });
    } else {
      createMutation.mutate(formData);
    }
  };

  const handleEdit = (service: Service) => {
    setEditingService(service);
    setFormData({
      name: service.name,
      code: service.code,
      description: service.description || '',
      item_label: service.item_label,
      user_label: service.user_label,
    });
    setShowForm(true);
  };

  const handleDelete = (service: Service) => {
    if (confirm(`'${service.name}' 서비스를 삭제하시겠습니까?\n관련된 모든 데이터가 삭제됩니다.`)) {
      deleteMutation.mutate(service.id);
    }
  };

  const handleSelect = (service: Service) => {
    setSelectedService(service);
    showNotification('info', `'${service.name}' 서비스가 선택되었습니다.`);
  };

  const columns = [
    {
      key: 'name',
      header: '서비스명',
      render: (service: Service) => (
        <div>
          <p className="font-medium">{service.name}</p>
          <p className="text-xs text-gray-500">{service.code}</p>
        </div>
      ),
    },
    {
      key: 'labels',
      header: '라벨',
      render: (service: Service) => (
        <div className="text-sm">
          <span className="badge badge-info mr-1">{service.item_label}</span>
          <span className="badge badge-success">{service.user_label}</span>
        </div>
      ),
    },
    {
      key: 'description',
      header: '설명',
      render: (service: Service) => (
        <span className="text-sm text-gray-500 truncate max-w-xs block">
          {service.description || '-'}
        </span>
      ),
    },
    {
      key: 'created_at',
      header: '생성일',
      render: (service: Service) => (
        <span className="text-sm">
          {new Date(service.created_at).toLocaleDateString('ko-KR')}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '작업',
      render: (service: Service) => (
        <div className="flex space-x-2">
          <button
            onClick={() => handleSelect(service)}
            className={`p-1 rounded ${
              selectedService?.id === service.id
                ? 'bg-green-100 text-green-600'
                : 'hover:bg-gray-100 text-gray-400'
            }`}
            title="서비스 선택"
          >
            <Check className="w-4 h-4" />
          </button>
          <button
            onClick={() => handleEdit(service)}
            className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-blue-600"
            title="수정"
          >
            <Edit className="w-4 h-4" />
          </button>
          <button
            onClick={() => handleDelete(service)}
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
        <h1 className="text-2xl font-bold text-gray-900">서비스 관리</h1>
        <button
          onClick={() => {
            setShowForm(true);
            setEditingService(null);
            resetForm();
          }}
          className="btn btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          서비스 추가
        </button>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h2 className="text-lg font-semibold mb-4">
              {editingService ? '서비스 수정' : '새 서비스'}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  서비스명 *
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  서비스 코드 * (영문 소문자, 숫자, 언더스코어)
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.code}
                  onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                  pattern="^[a-z0-9_]+$"
                  disabled={!!editingService}
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  설명
                </label>
                <textarea
                  className="input"
                  rows={3}
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    아이템 라벨
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={formData.item_label}
                    onChange={(e) => setFormData({ ...formData, item_label: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    사용자 라벨
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={formData.user_label}
                    onChange={(e) => setFormData({ ...formData, user_label: e.target.value })}
                  />
                </div>
              </div>
              <div className="flex justify-end space-x-2 pt-4">
                <button
                  type="button"
                  onClick={() => {
                    setShowForm(false);
                    setEditingService(null);
                    resetForm();
                  }}
                  className="btn btn-secondary"
                >
                  취소
                </button>
                <button type="submit" className="btn btn-primary">
                  {editingService ? '수정' : '생성'}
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
          data={data?.data.items || []}
          keyExtractor={(item) => item.id}
          loading={isLoading}
          emptyMessage="등록된 서비스가 없습니다."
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
