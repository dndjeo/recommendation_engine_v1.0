import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { usersApi } from '../api/client';
import { useStore } from '../stores/useStore';
import Table from '../components/common/Table';
import type { User, UserCreate } from '../types';
import { Plus, Edit, Trash2, AlertCircle } from 'lucide-react';

export default function UserManage() {
  const queryClient = useQueryClient();
  const { showNotification, selectedService } = useStore();
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [formData, setFormData] = useState<UserCreate>({
    external_id: '',
    metadata: {},
  });
  const [metadataJson, setMetadataJson] = useState('{}');

  const { data, isLoading } = useQuery({
    queryKey: ['users', selectedService?.id, page],
    queryFn: () => usersApi.list(selectedService!.id, page, 20),
    enabled: !!selectedService,
  });

  const createMutation = useMutation({
    mutationFn: (data: UserCreate) => usersApi.create(selectedService!.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      showNotification('success', '사용자가 생성되었습니다.');
      setShowForm(false);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `생성 실패: ${error.message}`);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<UserCreate> }) =>
      usersApi.update(selectedService!.id, id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      showNotification('success', '사용자가 수정되었습니다.');
      setEditingUser(null);
      setShowForm(false);
      resetForm();
    },
    onError: (error: Error) => {
      showNotification('error', `수정 실패: ${error.message}`);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => usersApi.delete(selectedService!.id, id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      showNotification('success', '사용자가 삭제되었습니다.');
    },
    onError: (error: Error) => {
      showNotification('error', `삭제 실패: ${error.message}`);
    },
  });

  const resetForm = () => {
    setFormData({
      external_id: '',
      metadata: {},
    });
    setMetadataJson('{}');
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const metadata = JSON.parse(metadataJson);
      const submitData = { ...formData, metadata };

      if (editingUser) {
        updateMutation.mutate({ id: editingUser.id, data: submitData });
      } else {
        createMutation.mutate(submitData);
      }
    } catch {
      showNotification('error', '메타데이터 JSON 형식이 올바르지 않습니다.');
    }
  };

  const handleEdit = (user: User) => {
    setEditingUser(user);
    setFormData({
      external_id: user.external_id,
      metadata: user.metadata || {},
    });
    setMetadataJson(JSON.stringify(user.metadata || {}, null, 2));
    setShowForm(true);
  };

  const handleDelete = (user: User) => {
    if (confirm(`'${user.external_id}' 사용자를 삭제하시겠습니까?`)) {
      deleteMutation.mutate(user.id);
    }
  };

  if (!selectedService) {
    return (
      <div className="card flex flex-col items-center justify-center py-12">
        <AlertCircle className="w-12 h-12 text-yellow-500 mb-4" />
        <h2 className="text-lg font-semibold text-gray-900 mb-2">서비스를 선택해주세요</h2>
        <p className="text-gray-500">
          사용자 관리를 위해 먼저 서비스 관리 메뉴에서 서비스를 선택하세요.
        </p>
      </div>
    );
  }

  const columns = [
    {
      key: 'external_id',
      header: '외부 ID',
      render: (user: User) => (
        <span className="font-mono text-sm font-medium">{user.external_id}</span>
      ),
    },
    {
      key: 'metadata',
      header: '메타데이터',
      render: (user: User) => (
        <span className="text-xs text-gray-500">
          {user.metadata ? `${Object.keys(user.metadata).length}개 필드` : '-'}
        </span>
      ),
    },
    {
      key: 'created_at',
      header: '생성일',
      render: (user: User) => (
        <span className="text-sm">
          {new Date(user.created_at).toLocaleDateString('ko-KR')}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '작업',
      render: (user: User) => (
        <div className="flex space-x-2">
          <button
            onClick={() => handleEdit(user)}
            className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-blue-600"
          >
            <Edit className="w-4 h-4" />
          </button>
          <button
            onClick={() => handleDelete(user)}
            className="p-1 hover:bg-gray-100 rounded text-gray-400 hover:text-red-600"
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
          <h1 className="text-2xl font-bold text-gray-900">
            {selectedService.user_label} 관리
          </h1>
          <p className="text-sm text-gray-500">{selectedService.name}</p>
        </div>
        <button
          onClick={() => {
            setShowForm(true);
            setEditingUser(null);
            resetForm();
          }}
          className="btn btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          {selectedService.user_label} 추가
        </button>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h2 className="text-lg font-semibold mb-4">
              {editingUser ? `${selectedService.user_label} 수정` : `새 ${selectedService.user_label}`}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  외부 ID *
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.external_id}
                  onChange={(e) => setFormData({ ...formData, external_id: e.target.value })}
                  disabled={!!editingUser}
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  메타데이터 (JSON)
                </label>
                <textarea
                  className="input font-mono text-sm"
                  rows={6}
                  value={metadataJson}
                  onChange={(e) => setMetadataJson(e.target.value)}
                />
              </div>
              <div className="flex justify-end space-x-2 pt-4">
                <button
                  type="button"
                  onClick={() => {
                    setShowForm(false);
                    setEditingUser(null);
                    resetForm();
                  }}
                  className="btn btn-secondary"
                >
                  취소
                </button>
                <button type="submit" className="btn btn-primary">
                  {editingUser ? '수정' : '생성'}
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
          keyExtractor={(user) => user.id}
          loading={isLoading}
          emptyMessage={`등록된 ${selectedService.user_label}이(가) 없습니다.`}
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
