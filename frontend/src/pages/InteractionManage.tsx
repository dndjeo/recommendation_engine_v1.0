import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { interactionsApi } from '../api/client';
import { useStore } from '../stores/useStore';
import Table from '../components/common/Table';
import type { Interaction, InteractionCreate } from '../types';
import { Plus, AlertCircle } from 'lucide-react';

export default function InteractionManage() {
  const queryClient = useQueryClient();
  const { showNotification, selectedService } = useStore();
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState<InteractionCreate>({
    user_external_id: '',
    item_external_id: '',
    interaction_type: 'view',
    value: undefined,
  });

  const { data, isLoading } = useQuery({
    queryKey: ['interactions', selectedService?.id, page],
    queryFn: () => interactionsApi.list(selectedService!.id, page, 20),
    enabled: !!selectedService,
  });

  const createMutation = useMutation({
    mutationFn: (data: InteractionCreate) =>
      interactionsApi.create(selectedService!.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['interactions'] });
      showNotification('success', '상호작용이 생성되었습니다.');
      setShowForm(false);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `생성 실패: ${error.message}`);
    },
  });

  const resetForm = () => {
    setFormData({
      user_external_id: '',
      item_external_id: '',
      interaction_type: 'view',
      value: undefined,
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createMutation.mutate(formData);
  };

  if (!selectedService) {
    return (
      <div className="card flex flex-col items-center justify-center py-12">
        <AlertCircle className="w-12 h-12 text-yellow-500 mb-4" />
        <h2 className="text-lg font-semibold text-gray-900 mb-2">서비스를 선택해주세요</h2>
        <p className="text-gray-500">
          상호작용 관리를 위해 먼저 서비스 관리 메뉴에서 서비스를 선택하세요.
        </p>
      </div>
    );
  }

  const interactionTypes = ['view', 'click', 'rate', 'purchase', 'like', 'share'];

  const columns = [
    {
      key: 'user_external_id',
      header: selectedService.user_label,
      render: (interaction: Interaction) => (
        <span className="font-mono text-sm">{interaction.user_external_id}</span>
      ),
    },
    {
      key: 'item_external_id',
      header: selectedService.item_label,
      render: (interaction: Interaction) => (
        <span className="font-mono text-sm">{interaction.item_external_id}</span>
      ),
    },
    {
      key: 'interaction_type',
      header: '유형',
      render: (interaction: Interaction) => (
        <span className="badge badge-info">{interaction.interaction_type}</span>
      ),
    },
    {
      key: 'value',
      header: '값',
      render: (interaction: Interaction) => (
        <span className="text-sm">
          {interaction.value !== null ? interaction.value : '-'}
        </span>
      ),
    },
    {
      key: 'created_at',
      header: '생성일시',
      render: (interaction: Interaction) => (
        <span className="text-sm">
          {new Date(interaction.created_at).toLocaleString('ko-KR')}
        </span>
      ),
    },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">상호작용 관리</h1>
          <p className="text-sm text-gray-500">{selectedService.name}</p>
        </div>
        <button
          onClick={() => {
            setShowForm(true);
            resetForm();
          }}
          className="btn btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          상호작용 추가
        </button>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h2 className="text-lg font-semibold mb-4">새 상호작용</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {selectedService.user_label} 외부 ID *
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.user_external_id}
                  onChange={(e) =>
                    setFormData({ ...formData, user_external_id: e.target.value })
                  }
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {selectedService.item_label} 외부 ID *
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.item_external_id}
                  onChange={(e) =>
                    setFormData({ ...formData, item_external_id: e.target.value })
                  }
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  상호작용 유형 *
                </label>
                <select
                  className="input"
                  value={formData.interaction_type}
                  onChange={(e) =>
                    setFormData({ ...formData, interaction_type: e.target.value })
                  }
                  required
                >
                  {interactionTypes.map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  값 (평점, 수량 등)
                </label>
                <input
                  type="number"
                  step="0.1"
                  className="input"
                  value={formData.value || ''}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      value: e.target.value ? parseFloat(e.target.value) : undefined,
                    })
                  }
                />
              </div>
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
                  생성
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
          keyExtractor={(interaction) => interaction.id}
          loading={isLoading}
          emptyMessage="등록된 상호작용이 없습니다."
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
