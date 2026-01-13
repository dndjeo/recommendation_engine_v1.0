import os
from uuid import UUID
from typing import List, Optional, Dict
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult
from app.recom_engine.models import Model


class ModelCache:
    """모델 캐시 관리"""

    def __init__(self, max_size: int = 10):
        self.max_size = max_size
        self._cache: Dict[str, BaseRecommender] = {}
        self._access_order: List[str] = []

    def get(self, model_id: str) -> Optional[BaseRecommender]:
        """캐시에서 모델 조회"""
        if model_id in self._cache:
            # Update access order (LRU)
            self._access_order.remove(model_id)
            self._access_order.append(model_id)
            return self._cache[model_id]
        return None

    def put(self, model_id: str, model: BaseRecommender):
        """캐시에 모델 저장"""
        if model_id in self._cache:
            return

        # Evict oldest if at capacity
        if len(self._cache) >= self.max_size:
            oldest = self._access_order.pop(0)
            del self._cache[oldest]

        self._cache[model_id] = model
        self._access_order.append(model_id)

    def invalidate(self, model_id: str):
        """캐시에서 모델 제거"""
        if model_id in self._cache:
            del self._cache[model_id]
            self._access_order.remove(model_id)

    def clear(self):
        """캐시 전체 비우기"""
        self._cache.clear()
        self._access_order.clear()


# Global model cache
_model_cache = ModelCache(max_size=10)


class Predictor:
    """추천 예측 수행"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.cache = _model_cache

    async def get_active_model(
        self,
        service_id: UUID,
        algorithm: str = None
    ) -> Optional[Model]:
        """활성화된 모델 조회"""
        query = select(Model).where(
            Model.service_id == service_id,
            Model.is_active == True
        )

        if algorithm:
            query = query.where(Model.algorithm == algorithm)

        query = query.order_by(Model.created_at.desc())

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_latest_model(
        self,
        service_id: UUID,
        algorithm: str = None
    ) -> Optional[Model]:
        """최신 모델 조회 (활성화 여부 무관)"""
        query = select(Model).where(Model.service_id == service_id)

        if algorithm:
            query = query.where(Model.algorithm == algorithm)

        query = query.order_by(Model.created_at.desc())

        result = await self.db.execute(query)
        return result.scalars().first()

    def _load_model(self, model: Model) -> BaseRecommender:
        """모델 파일 로드 (캐시 활용)"""
        model_id = str(model.id)

        # Check cache
        cached = self.cache.get(model_id)
        if cached:
            return cached

        # Load from file
        if not model.file_path or not os.path.exists(model.file_path):
            raise FileNotFoundError(f"Model file not found: {model.file_path}")

        recommender = BaseRecommender.load(model.file_path)

        # Cache the model
        self.cache.put(model_id, recommender)

        return recommender

    async def recommend_for_user(
        self,
        service_id: UUID,
        user_id: str,
        algorithm: str = None,
        top_k: int = 10,
        exclude_items: List[str] = None
    ) -> List[RecommendationResult]:
        """사용자에게 아이템 추천"""
        # Get active or latest model
        model = await self.get_active_model(service_id, algorithm)
        if not model:
            model = await self.get_latest_model(service_id, algorithm)

        if not model:
            return []

        try:
            recommender = self._load_model(model)
            return recommender.recommend(user_id, top_k, exclude_items)
        except Exception as e:
            print(f"Recommendation error: {e}")
            return []

    async def get_similar_items(
        self,
        service_id: UUID,
        item_id: str,
        algorithm: str = None,
        top_k: int = 10
    ) -> List[RecommendationResult]:
        """유사한 아이템 추천"""
        model = await self.get_active_model(service_id, algorithm)
        if not model:
            model = await self.get_latest_model(service_id, algorithm)

        if not model:
            return []

        try:
            recommender = self._load_model(model)
            return recommender.similar_items(item_id, top_k)
        except Exception as e:
            print(f"Similar items error: {e}")
            return []

    async def get_popular_items(
        self,
        service_id: UUID,
        top_k: int = 10
    ) -> List[RecommendationResult]:
        """인기 아이템 조회"""
        # Try to use popular algorithm model
        model = await self.get_active_model(service_id, "popular")
        if not model:
            model = await self.get_latest_model(service_id, "popular")

        if not model:
            # Fallback: use any available model
            model = await self.get_latest_model(service_id)

        if not model:
            return []

        try:
            recommender = self._load_model(model)

            # If it's a PopularItemsRecommender, use its specific method
            if hasattr(recommender, 'get_popular_items'):
                return recommender.get_popular_items(top_k)
            else:
                # Fallback: recommend for a non-existent user (will return popular items)
                return recommender.recommend("__popular__", top_k)
        except Exception as e:
            print(f"Popular items error: {e}")
            return []
