from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import pandas as pd
import joblib


@dataclass
class RecommendationResult:
    """추천 결과를 담는 데이터 클래스"""
    item_id: str
    score: float
    metadata: Optional[Dict[str, Any]] = field(default_factory=dict)


class BaseRecommender(ABC):
    """모든 추천 알고리즘의 베이스 클래스"""

    name: str = "base"
    description: str = "Base recommender class"
    default_params: Dict[str, Any] = {}

    def __init__(self, params: Dict[str, Any] = None):
        self.params = {**self.default_params, **(params or {})}
        self.model = None
        self.is_fitted = False
        self.user_mapping = {}  # external_id -> internal_idx
        self.item_mapping = {}  # external_id -> internal_idx
        self.reverse_user_mapping = {}  # internal_idx -> external_id
        self.reverse_item_mapping = {}  # internal_idx -> external_id

    @abstractmethod
    def fit(
        self,
        interactions: pd.DataFrame,
        items: Optional[pd.DataFrame] = None,
        users: Optional[pd.DataFrame] = None
    ) -> "BaseRecommender":
        """
        모델 학습

        Args:
            interactions: DataFrame with columns [user_id, item_id, value]
            items: DataFrame with item metadata (optional)
            users: DataFrame with user metadata (optional)

        Returns:
            self
        """
        pass

    @abstractmethod
    def recommend(
        self,
        user_id: str,
        top_k: int = 10,
        exclude_items: List[str] = None
    ) -> List[RecommendationResult]:
        """
        사용자에게 아이템 추천

        Args:
            user_id: 사용자 ID (external_id)
            top_k: 추천할 아이템 수
            exclude_items: 제외할 아이템 ID 목록

        Returns:
            추천 결과 리스트
        """
        pass

    @abstractmethod
    def similar_items(
        self,
        item_id: str,
        top_k: int = 10
    ) -> List[RecommendationResult]:
        """
        유사한 아이템 추천

        Args:
            item_id: 아이템 ID (external_id)
            top_k: 추천할 아이템 수

        Returns:
            유사 아이템 리스트
        """
        pass

    def _build_mappings(self, interactions: pd.DataFrame):
        """사용자/아이템 ID 매핑 생성"""
        unique_users = interactions['user_id'].unique()
        unique_items = interactions['item_id'].unique()

        self.user_mapping = {uid: idx for idx, uid in enumerate(unique_users)}
        self.item_mapping = {iid: idx for idx, iid in enumerate(unique_items)}
        self.reverse_user_mapping = {idx: uid for uid, idx in self.user_mapping.items()}
        self.reverse_item_mapping = {idx: iid for iid, idx in self.item_mapping.items()}

    def save(self, path: str) -> None:
        """모델 저장"""
        joblib.dump(self, path)

    @classmethod
    def load(cls, path: str) -> "BaseRecommender":
        """모델 로드"""
        return joblib.load(path)

    @classmethod
    def get_param_schema(cls) -> Dict[str, Any]:
        """
        파라미터 스키마 반환 (프론트엔드 폼 생성용)

        Returns:
            JSON Schema 형식의 파라미터 정의
        """
        return {
            "type": "object",
            "properties": {},
            "required": []
        }
