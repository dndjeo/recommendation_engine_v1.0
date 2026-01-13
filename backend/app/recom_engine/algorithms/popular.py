from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from collections import Counter

from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult


class PopularItemsRecommender(BaseRecommender):
    """
    인기도 기반 추천 알고리즘

    가장 많이 상호작용된 아이템을 추천 (콜드 스타트 문제 해결용)
    """

    name = "popular"
    description = "인기도 기반 추천 (가장 인기 있는 아이템 추천, 콜드 스타트용)"
    default_params = {
        "time_decay": False,  # 시간 감쇠 적용 여부
        "decay_days": 30,  # 감쇠 기준 일수
        "score_type": "count",  # "count" or "average_rating"
    }

    def __init__(self, params: Dict[str, Any] = None):
        super().__init__(params)
        self.item_scores = {}
        self.item_counts = {}
        self.user_interactions = {}

    def fit(
        self,
        interactions: pd.DataFrame,
        items: Optional[pd.DataFrame] = None,
        users: Optional[pd.DataFrame] = None
    ) -> "PopularItemsRecommender":
        """모델 학습"""
        # Build ID mappings
        self._build_mappings(interactions)

        score_type = self.params.get("score_type", "count")

        if score_type == "count":
            # Count-based popularity
            item_counts = Counter(interactions['item_id'])
            max_count = max(item_counts.values()) if item_counts else 1

            self.item_scores = {
                item_id: count / max_count
                for item_id, count in item_counts.items()
            }
            self.item_counts = dict(item_counts)

        elif score_type == "average_rating":
            # Average rating-based popularity
            item_stats = interactions.groupby('item_id').agg({
                'value': ['mean', 'count']
            }).reset_index()
            item_stats.columns = ['item_id', 'mean_rating', 'count']

            # Bayesian average to handle items with few ratings
            global_mean = interactions['value'].mean()
            min_count = 5  # Minimum count for reliable rating

            for _, row in item_stats.iterrows():
                item_id = row['item_id']
                count = row['count']
                mean = row['mean_rating']

                # Bayesian average
                score = (count * mean + min_count * global_mean) / (count + min_count)
                self.item_scores[item_id] = score
                self.item_counts[item_id] = count

        # Build user interaction history
        for user_id in interactions['user_id'].unique():
            user_items = interactions[interactions['user_id'] == user_id]['item_id'].tolist()
            self.user_interactions[user_id] = set(user_items)

        self.is_fitted = True
        return self

    def recommend(
        self,
        user_id: str,
        top_k: int = 10,
        exclude_items: List[str] = None
    ) -> List[RecommendationResult]:
        """사용자에게 인기 아이템 추천"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        # Get user's already interacted items
        exclude_set = set(exclude_items) if exclude_items else set()

        if user_id in self.user_interactions:
            exclude_set.update(self.user_interactions[user_id])

        # Sort items by score
        sorted_items = sorted(
            self.item_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        results = []
        for item_id, score in sorted_items:
            if len(results) >= top_k:
                break
            if item_id not in exclude_set:
                results.append(RecommendationResult(
                    item_id=item_id,
                    score=float(score),
                    metadata={"interaction_count": self.item_counts.get(item_id, 0)}
                ))

        return results

    def similar_items(
        self,
        item_id: str,
        top_k: int = 10
    ) -> List[RecommendationResult]:
        """
        유사 아이템 추천 (인기도 기반에서는 단순히 다른 인기 아이템 반환)

        Note: 인기도 기반 알고리즘은 아이템 간 유사도를 계산하지 않으므로,
        단순히 해당 아이템을 제외한 인기 아이템을 반환합니다.
        """
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        sorted_items = sorted(
            self.item_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        results = []
        for other_item_id, score in sorted_items:
            if len(results) >= top_k:
                break
            if other_item_id != item_id:
                results.append(RecommendationResult(
                    item_id=other_item_id,
                    score=float(score),
                    metadata={"interaction_count": self.item_counts.get(other_item_id, 0)}
                ))

        return results

    def get_popular_items(self, top_k: int = 10) -> List[RecommendationResult]:
        """전체 인기 아이템 조회 (사용자 무관)"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        sorted_items = sorted(
            self.item_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_k]

        return [
            RecommendationResult(
                item_id=item_id,
                score=float(score),
                metadata={"interaction_count": self.item_counts.get(item_id, 0)}
            )
            for item_id, score in sorted_items
        ]

    @classmethod
    def get_param_schema(cls) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "score_type": {
                    "type": "string",
                    "enum": ["count", "average_rating"],
                    "default": "count",
                    "description": "인기도 계산 방식 (count: 상호작용 수, average_rating: 평균 평점)"
                },
                "time_decay": {
                    "type": "boolean",
                    "default": False,
                    "description": "시간 감쇠 적용 여부 (최근 상호작용에 가중치)"
                },
                "decay_days": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 365,
                    "default": 30,
                    "description": "시간 감쇠 기준 일수"
                }
            }
        }
