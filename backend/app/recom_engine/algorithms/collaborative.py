from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity

from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult


class CollaborativeFilteringRecommender(BaseRecommender):
    """
    협업 필터링 추천 알고리즘 (User-based / Item-based)

    사용자-아이템 상호작용 패턴을 기반으로 추천
    """

    name = "collaborative"
    description = "협업 필터링 기반 추천 (유사 사용자/아이템 패턴 활용)"
    default_params = {
        "method": "item",  # "user" or "item"
        "k_neighbors": 20,  # 유사도 계산에 사용할 이웃 수
        "min_interactions": 1,  # 최소 상호작용 수
    }

    def __init__(self, params: Dict[str, Any] = None):
        super().__init__(params)
        self.interaction_matrix = None
        self.similarity_matrix = None

    def fit(
        self,
        interactions: pd.DataFrame,
        items: Optional[pd.DataFrame] = None,
        users: Optional[pd.DataFrame] = None
    ) -> "CollaborativeFilteringRecommender":
        """모델 학습"""
        # Build ID mappings
        self._build_mappings(interactions)

        n_users = len(self.user_mapping)
        n_items = len(self.item_mapping)

        # Build interaction matrix
        row_indices = interactions['user_id'].map(self.user_mapping).values
        col_indices = interactions['item_id'].map(self.item_mapping).values
        values = interactions['value'].fillna(1.0).values

        self.interaction_matrix = csr_matrix(
            (values, (row_indices, col_indices)),
            shape=(n_users, n_items)
        )

        # Calculate similarity matrix
        method = self.params.get("method", "item")

        if method == "item":
            # Item-based: similarity between items
            self.similarity_matrix = cosine_similarity(self.interaction_matrix.T)
        else:
            # User-based: similarity between users
            self.similarity_matrix = cosine_similarity(self.interaction_matrix)

        self.is_fitted = True
        return self

    def recommend(
        self,
        user_id: str,
        top_k: int = 10,
        exclude_items: List[str] = None
    ) -> List[RecommendationResult]:
        """사용자에게 아이템 추천"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        if user_id not in self.user_mapping:
            return []

        user_idx = self.user_mapping[user_id]
        user_interactions = self.interaction_matrix[user_idx].toarray().flatten()

        method = self.params.get("method", "item")

        if method == "item":
            # Item-based CF
            scores = np.zeros(len(self.item_mapping))
            for item_idx, rating in enumerate(user_interactions):
                if rating > 0:
                    scores += rating * self.similarity_matrix[item_idx]

            # Normalize by sum of similarities
            interacted_items = np.where(user_interactions > 0)[0]
            for i in range(len(scores)):
                sim_sum = np.sum(np.abs(self.similarity_matrix[i, interacted_items]))
                if sim_sum > 0:
                    scores[i] /= sim_sum
        else:
            # User-based CF
            k = self.params.get("k_neighbors", 20)
            user_similarities = self.similarity_matrix[user_idx]
            similar_users = np.argsort(user_similarities)[::-1][1:k+1]

            scores = np.zeros(len(self.item_mapping))
            sim_sum = 0

            for sim_user_idx in similar_users:
                sim = user_similarities[sim_user_idx]
                if sim > 0:
                    scores += sim * self.interaction_matrix[sim_user_idx].toarray().flatten()
                    sim_sum += sim

            if sim_sum > 0:
                scores /= sim_sum

        # Exclude already interacted items
        scores[user_interactions > 0] = -np.inf

        # Exclude specified items
        if exclude_items:
            for item_id in exclude_items:
                if item_id in self.item_mapping:
                    scores[self.item_mapping[item_id]] = -np.inf

        # Get top-k items
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if scores[idx] > -np.inf:
                results.append(RecommendationResult(
                    item_id=self.reverse_item_mapping[idx],
                    score=float(scores[idx]),
                ))

        return results

    def similar_items(
        self,
        item_id: str,
        top_k: int = 10
    ) -> List[RecommendationResult]:
        """유사한 아이템 추천"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        if item_id not in self.item_mapping:
            return []

        item_idx = self.item_mapping[item_id]

        method = self.params.get("method", "item")

        if method == "item":
            similarities = self.similarity_matrix[item_idx]
        else:
            # For user-based, compute item similarity from interactions
            item_vector = self.interaction_matrix[:, item_idx].toarray().flatten()
            all_items = self.interaction_matrix.toarray().T
            similarities = cosine_similarity([item_vector], all_items)[0]

        # Exclude the item itself
        similarities[item_idx] = -np.inf

        # Get top-k similar items
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if similarities[idx] > -np.inf:
                results.append(RecommendationResult(
                    item_id=self.reverse_item_mapping[idx],
                    score=float(similarities[idx]),
                ))

        return results

    @classmethod
    def get_param_schema(cls) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "method": {
                    "type": "string",
                    "enum": ["user", "item"],
                    "default": "item",
                    "description": "협업 필터링 방식 (user: 사용자 기반, item: 아이템 기반)"
                },
                "k_neighbors": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "default": 20,
                    "description": "유사도 계산에 사용할 이웃 수"
                },
                "min_interactions": {
                    "type": "integer",
                    "minimum": 1,
                    "default": 1,
                    "description": "추천 대상이 되기 위한 최소 상호작용 수"
                }
            }
        }
