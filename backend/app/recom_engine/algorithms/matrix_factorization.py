from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from scipy.sparse import csr_matrix

from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult


class MatrixFactorizationRecommender(BaseRecommender):
    """
    행렬 분해 기반 추천 알고리즘 (ALS - Alternating Least Squares)

    사용자-아이템 행렬을 저차원 잠재 요인으로 분해하여 추천
    """

    name = "matrix_factorization"
    description = "행렬 분해 기반 추천 (ALS 알고리즘, 잠재 요인 모델)"
    default_params = {
        "n_factors": 50,  # 잠재 요인 수
        "n_iterations": 20,  # 반복 횟수
        "regularization": 0.01,  # 정규화 파라미터
        "learning_rate": 0.01,  # 학습률 (SGD용)
    }

    def __init__(self, params: Dict[str, Any] = None):
        super().__init__(params)
        self.user_factors = None
        self.item_factors = None
        self.global_mean = 0
        self.user_bias = None
        self.item_bias = None

    def fit(
        self,
        interactions: pd.DataFrame,
        items: Optional[pd.DataFrame] = None,
        users: Optional[pd.DataFrame] = None
    ) -> "MatrixFactorizationRecommender":
        """모델 학습 (ALS 알고리즘)"""
        # Build ID mappings
        self._build_mappings(interactions)

        n_users = len(self.user_mapping)
        n_items = len(self.item_mapping)
        n_factors = self.params.get("n_factors", 50)
        n_iterations = self.params.get("n_iterations", 20)
        reg = self.params.get("regularization", 0.01)

        # Build interaction matrix
        row_indices = interactions['user_id'].map(self.user_mapping).values
        col_indices = interactions['item_id'].map(self.item_mapping).values
        values = interactions['value'].fillna(1.0).values

        interaction_matrix = csr_matrix(
            (values, (row_indices, col_indices)),
            shape=(n_users, n_items)
        )

        # Calculate global mean and biases
        self.global_mean = np.mean(values)

        # Initialize factors randomly
        np.random.seed(42)
        self.user_factors = np.random.normal(0, 0.1, (n_users, n_factors))
        self.item_factors = np.random.normal(0, 0.1, (n_items, n_factors))
        self.user_bias = np.zeros(n_users)
        self.item_bias = np.zeros(n_items)

        # Convert to dense for ALS (works well for smaller datasets)
        R = interaction_matrix.toarray()
        mask = R > 0

        # ALS iterations
        for iteration in range(n_iterations):
            # Update user factors
            for u in range(n_users):
                items_u = np.where(mask[u])[0]
                if len(items_u) == 0:
                    continue

                V_u = self.item_factors[items_u]
                R_u = R[u, items_u] - self.global_mean - self.user_bias[u] - self.item_bias[items_u]

                A = V_u.T @ V_u + reg * np.eye(n_factors)
                b = V_u.T @ R_u
                self.user_factors[u] = np.linalg.solve(A, b)

                # Update user bias
                pred = self.item_factors[items_u] @ self.user_factors[u]
                self.user_bias[u] = np.mean(R[u, items_u] - self.global_mean - self.item_bias[items_u] - pred)

            # Update item factors
            for i in range(n_items):
                users_i = np.where(mask[:, i])[0]
                if len(users_i) == 0:
                    continue

                U_i = self.user_factors[users_i]
                R_i = R[users_i, i] - self.global_mean - self.user_bias[users_i] - self.item_bias[i]

                A = U_i.T @ U_i + reg * np.eye(n_factors)
                b = U_i.T @ R_i
                self.item_factors[i] = np.linalg.solve(A, b)

                # Update item bias
                pred = self.user_factors[users_i] @ self.item_factors[i]
                self.item_bias[i] = np.mean(R[users_i, i] - self.global_mean - self.user_bias[users_i] - pred)

        self.is_fitted = True
        return self

    def _predict(self, user_idx: int, item_idx: int) -> float:
        """단일 사용자-아이템 평점 예측"""
        return (
            self.global_mean +
            self.user_bias[user_idx] +
            self.item_bias[item_idx] +
            np.dot(self.user_factors[user_idx], self.item_factors[item_idx])
        )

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

        # Predict scores for all items
        scores = (
            self.global_mean +
            self.user_bias[user_idx] +
            self.item_bias +
            self.item_factors @ self.user_factors[user_idx]
        )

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
        """유사한 아이템 추천 (잠재 요인 공간에서의 유사도)"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        if item_id not in self.item_mapping:
            return []

        item_idx = self.item_mapping[item_id]
        item_vector = self.item_factors[item_idx]

        # Calculate cosine similarity with all items
        norms = np.linalg.norm(self.item_factors, axis=1)
        item_norm = np.linalg.norm(item_vector)

        # Avoid division by zero
        norms = np.where(norms == 0, 1e-10, norms)
        item_norm = max(item_norm, 1e-10)

        similarities = (self.item_factors @ item_vector) / (norms * item_norm)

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
                "n_factors": {
                    "type": "integer",
                    "minimum": 5,
                    "maximum": 200,
                    "default": 50,
                    "description": "잠재 요인 수"
                },
                "n_iterations": {
                    "type": "integer",
                    "minimum": 5,
                    "maximum": 100,
                    "default": 20,
                    "description": "학습 반복 횟수"
                },
                "regularization": {
                    "type": "number",
                    "minimum": 0.001,
                    "maximum": 1.0,
                    "default": 0.01,
                    "description": "정규화 파라미터 (과적합 방지)"
                }
            }
        }
