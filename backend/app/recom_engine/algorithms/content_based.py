from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult


class ContentBasedRecommender(BaseRecommender):
    """
    콘텐츠 기반 추천 알고리즘

    아이템의 메타데이터(특성)를 기반으로 유사한 아이템 추천
    """

    name = "content_based"
    description = "콘텐츠 기반 추천 (아이템 메타데이터 유사도 활용)"
    default_params = {
        "feature_fields": [],  # 사용할 메타데이터 필드
        "use_category": True,
        "use_name": True,
        "tfidf_max_features": 1000,
    }

    def __init__(self, params: Dict[str, Any] = None):
        super().__init__(params)
        self.item_features = None
        self.similarity_matrix = None
        self.vectorizer = None
        self.items_df = None
        self.user_profiles = {}

    def fit(
        self,
        interactions: pd.DataFrame,
        items: Optional[pd.DataFrame] = None,
        users: Optional[pd.DataFrame] = None
    ) -> "ContentBasedRecommender":
        """모델 학습"""
        if items is None or items.empty:
            raise ValueError("Content-based filtering requires item metadata")

        # Build ID mappings
        self._build_mappings(interactions)

        # Store items dataframe
        self.items_df = items.copy()

        # Build content features for each item
        content_strings = []
        for _, row in items.iterrows():
            parts = []

            # Add name if configured
            if self.params.get("use_name", True) and "name" in row:
                parts.append(str(row["name"]))

            # Add category if configured
            if self.params.get("use_category", True) and "category" in row and row["category"]:
                parts.append(str(row["category"]))

            # Add specified metadata fields
            feature_fields = self.params.get("feature_fields", [])
            if "metadata" in row and row["metadata"]:
                metadata = row["metadata"]
                for field in feature_fields:
                    if field in metadata:
                        value = metadata[field]
                        if isinstance(value, list):
                            parts.extend([str(v) for v in value])
                        else:
                            parts.append(str(value))

            content_strings.append(" ".join(parts))

        # Create TF-IDF vectors
        self.vectorizer = TfidfVectorizer(
            max_features=self.params.get("tfidf_max_features", 1000),
            stop_words=None,  # Keep all words for multi-language support
        )

        self.item_features = self.vectorizer.fit_transform(content_strings)

        # Calculate similarity matrix
        self.similarity_matrix = cosine_similarity(self.item_features)

        # Build user profiles based on their interactions
        self._build_user_profiles(interactions, items)

        self.is_fitted = True
        return self

    def _build_user_profiles(self, interactions: pd.DataFrame, items: pd.DataFrame):
        """사용자 프로필 생성 (상호작용한 아이템들의 가중 평균)"""
        items_index = {row["item_id"]: idx for idx, row in items.iterrows()}

        for user_id in interactions['user_id'].unique():
            user_interactions = interactions[interactions['user_id'] == user_id]

            profile = np.zeros(self.item_features.shape[1])
            total_weight = 0

            for _, row in user_interactions.iterrows():
                item_id = row['item_id']
                if item_id in items_index:
                    idx = items_index[item_id]
                    weight = row.get('value', 1.0) if pd.notna(row.get('value')) else 1.0
                    profile += weight * self.item_features[idx].toarray().flatten()
                    total_weight += weight

            if total_weight > 0:
                profile /= total_weight

            self.user_profiles[user_id] = profile

    def recommend(
        self,
        user_id: str,
        top_k: int = 10,
        exclude_items: List[str] = None
    ) -> List[RecommendationResult]:
        """사용자에게 아이템 추천"""
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")

        if user_id not in self.user_profiles:
            return []

        user_profile = self.user_profiles[user_id]

        # Calculate similarity between user profile and all items
        scores = cosine_similarity([user_profile], self.item_features)[0]

        # Get user's interacted items to exclude
        exclude_set = set()
        if user_id in self.user_mapping:
            # Items already interacted
            pass  # Will be handled by exclude_items

        if exclude_items:
            exclude_set.update(exclude_items)

        # Get top-k items
        results = []
        sorted_indices = np.argsort(scores)[::-1]

        for idx in sorted_indices:
            if len(results) >= top_k:
                break

            item_id = self.items_df.iloc[idx]["item_id"]
            if item_id not in exclude_set:
                results.append(RecommendationResult(
                    item_id=item_id,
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

        # Find item index
        item_indices = self.items_df[self.items_df["item_id"] == item_id].index
        if len(item_indices) == 0:
            return []

        item_idx = item_indices[0]
        similarities = self.similarity_matrix[item_idx]

        # Exclude the item itself
        similarities = similarities.copy()
        similarities[item_idx] = -np.inf

        # Get top-k similar items
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if similarities[idx] > -np.inf:
                results.append(RecommendationResult(
                    item_id=self.items_df.iloc[idx]["item_id"],
                    score=float(similarities[idx]),
                ))

        return results

    @classmethod
    def get_param_schema(cls) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "feature_fields": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": [],
                    "description": "추천에 사용할 메타데이터 필드 목록"
                },
                "use_category": {
                    "type": "boolean",
                    "default": True,
                    "description": "카테고리 정보 사용 여부"
                },
                "use_name": {
                    "type": "boolean",
                    "default": True,
                    "description": "아이템 이름 사용 여부"
                },
                "tfidf_max_features": {
                    "type": "integer",
                    "minimum": 100,
                    "maximum": 10000,
                    "default": 1000,
                    "description": "TF-IDF 최대 특성 수"
                }
            }
        }
