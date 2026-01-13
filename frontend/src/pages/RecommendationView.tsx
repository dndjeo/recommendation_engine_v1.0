import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { recommendApi, algorithmsApi } from '../api/client';
import { useStore } from '../stores/useStore';
import type { Algorithm, RecommendationItem } from '../types';
import { AlertCircle, Search, Sparkles, TrendingUp, Users } from 'lucide-react';

export default function RecommendationView() {
  const { selectedService } = useStore();
  const [mode, setMode] = useState<'user' | 'similar' | 'popular'>('user');
  const [userId, setUserId] = useState('');
  const [itemId, setItemId] = useState('');
  const [algorithm, setAlgorithm] = useState('');
  const [topK, setTopK] = useState(10);
  const [searchTriggered, setSearchTriggered] = useState(false);

  const { data: algorithmsData } = useQuery({
    queryKey: ['algorithms'],
    queryFn: algorithmsApi.list,
  });

  const { data: userRecommendations, isLoading: userLoading } = useQuery({
    queryKey: ['recommendations', 'user', selectedService?.id, userId, algorithm, topK],
    queryFn: () =>
      recommendApi.forUser(selectedService!.id, userId, {
        algorithm: algorithm || undefined,
        top_k: topK,
      }),
    enabled: !!selectedService && mode === 'user' && !!userId && searchTriggered,
  });

  const { data: similarItems, isLoading: similarLoading } = useQuery({
    queryKey: ['recommendations', 'similar', selectedService?.id, itemId, algorithm, topK],
    queryFn: () =>
      recommendApi.similarItems(selectedService!.id, itemId, {
        algorithm: algorithm || undefined,
        top_k: topK,
      }),
    enabled: !!selectedService && mode === 'similar' && !!itemId && searchTriggered,
  });

  const { data: popularItems, isLoading: popularLoading } = useQuery({
    queryKey: ['recommendations', 'popular', selectedService?.id, topK],
    queryFn: () => recommendApi.popular(selectedService!.id, topK),
    enabled: !!selectedService && mode === 'popular' && searchTriggered,
  });

  const handleSearch = () => {
    setSearchTriggered(true);
  };

  const algorithms = algorithmsData?.data.algorithms || [];

  const getCurrentRecommendations = (): RecommendationItem[] => {
    if (mode === 'user') return userRecommendations?.data.recommendations || [];
    if (mode === 'similar') return similarItems?.data.recommendations || [];
    if (mode === 'popular') return popularItems?.data.recommendations || [];
    return [];
  };

  const isLoading = userLoading || similarLoading || popularLoading;
  const recommendations = getCurrentRecommendations();

  if (!selectedService) {
    return (
      <div className="card flex flex-col items-center justify-center py-12">
        <AlertCircle className="w-12 h-12 text-yellow-500 mb-4" />
        <h2 className="text-lg font-semibold text-gray-900 mb-2">서비스를 선택해주세요</h2>
        <p className="text-gray-500">
          추천 테스트를 위해 먼저 서비스 관리 메뉴에서 서비스를 선택하세요.
        </p>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">추천 테스트</h1>
        <p className="text-sm text-gray-500">{selectedService.name}</p>
      </div>

      {/* Mode Tabs */}
      <div className="card mb-6">
        <div className="flex space-x-4 mb-6">
          <button
            onClick={() => {
              setMode('user');
              setSearchTriggered(false);
            }}
            className={`flex items-center px-4 py-2 rounded-lg transition-colors ${
              mode === 'user'
                ? 'bg-blue-100 text-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <Users className="w-4 h-4 mr-2" />
            사용자별 추천
          </button>
          <button
            onClick={() => {
              setMode('similar');
              setSearchTriggered(false);
            }}
            className={`flex items-center px-4 py-2 rounded-lg transition-colors ${
              mode === 'similar'
                ? 'bg-blue-100 text-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <Sparkles className="w-4 h-4 mr-2" />
            유사 아이템
          </button>
          <button
            onClick={() => {
              setMode('popular');
              setSearchTriggered(false);
            }}
            className={`flex items-center px-4 py-2 rounded-lg transition-colors ${
              mode === 'popular'
                ? 'bg-blue-100 text-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <TrendingUp className="w-4 h-4 mr-2" />
            인기 아이템
          </button>
        </div>

        {/* Search Form */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {mode === 'user' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {selectedService.user_label} 외부 ID
              </label>
              <input
                type="text"
                className="input"
                value={userId}
                onChange={(e) => {
                  setUserId(e.target.value);
                  setSearchTriggered(false);
                }}
                placeholder="user_001"
              />
            </div>
          )}

          {mode === 'similar' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {selectedService.item_label} 외부 ID
              </label>
              <input
                type="text"
                className="input"
                value={itemId}
                onChange={(e) => {
                  setItemId(e.target.value);
                  setSearchTriggered(false);
                }}
                placeholder="item_001"
              />
            </div>
          )}

          {mode !== 'popular' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                알고리즘 (선택)
              </label>
              <select
                className="input"
                value={algorithm}
                onChange={(e) => {
                  setAlgorithm(e.target.value);
                  setSearchTriggered(false);
                }}
              >
                <option value="">자동 선택</option>
                {algorithms.map((algo: Algorithm) => (
                  <option key={algo.name} value={algo.name}>
                    {algo.name}
                  </option>
                ))}
              </select>
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              추천 개수
            </label>
            <input
              type="number"
              className="input"
              value={topK}
              onChange={(e) => {
                setTopK(parseInt(e.target.value) || 10);
                setSearchTriggered(false);
              }}
              min={1}
              max={100}
            />
          </div>

          <div className="flex items-end">
            <button
              onClick={handleSearch}
              className="btn btn-primary w-full flex items-center justify-center"
              disabled={
                (mode === 'user' && !userId) || (mode === 'similar' && !itemId)
              }
            >
              <Search className="w-4 h-4 mr-2" />
              추천 조회
            </button>
          </div>
        </div>
      </div>

      {/* Results */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">추천 결과</h2>

        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        ) : !searchTriggered ? (
          <div className="text-center py-12 text-gray-500">
            위에서 조건을 입력하고 "추천 조회" 버튼을 클릭하세요.
          </div>
        ) : recommendations.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            추천 결과가 없습니다. 모델이 학습되었는지 확인하세요.
          </div>
        ) : (
          <div className="space-y-3">
            {recommendations.map((item: RecommendationItem, index: number) => (
              <div
                key={item.item_id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
              >
                <div className="flex items-center">
                  <span className="flex items-center justify-center w-8 h-8 bg-blue-100 text-blue-600 font-bold rounded-full mr-4">
                    {index + 1}
                  </span>
                  <div>
                    <p className="font-medium text-gray-900 font-mono">
                      {item.item_id}
                    </p>
                    {item.metadata && Object.keys(item.metadata).length > 0 && (
                      <p className="text-xs text-gray-500">
                        {JSON.stringify(item.metadata)}
                      </p>
                    )}
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-500">점수</p>
                  <p className="font-mono font-medium">{item.score.toFixed(4)}</p>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Meta Info */}
        {searchTriggered && recommendations.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200 text-sm text-gray-500">
            {mode === 'user' && userRecommendations?.data && (
              <span>
                알고리즘: {userRecommendations.data.algorithm || '알 수 없음'} |
                모델 버전: {userRecommendations.data.model_version || '-'}
              </span>
            )}
            {mode === 'similar' && similarItems?.data && (
              <span>
                알고리즘: {similarItems.data.algorithm || '알 수 없음'} |
                모델 버전: {similarItems.data.model_version || '-'}
              </span>
            )}
            {mode === 'popular' && popularItems?.data && (
              <span>알고리즘: {popularItems.data.algorithm || 'popular'}</span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
