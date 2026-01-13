from app.recom_engine.algorithms.base import BaseRecommender, RecommendationResult
from app.recom_engine.algorithms.collaborative import CollaborativeFilteringRecommender
from app.recom_engine.algorithms.content_based import ContentBasedRecommender
from app.recom_engine.algorithms.matrix_factorization import MatrixFactorizationRecommender
from app.recom_engine.algorithms.popular import PopularItemsRecommender

# Algorithm registry
ALGORITHM_REGISTRY = {
    "collaborative": CollaborativeFilteringRecommender,
    "content_based": ContentBasedRecommender,
    "matrix_factorization": MatrixFactorizationRecommender,
    "popular": PopularItemsRecommender,
}


def get_algorithm(name: str) -> type:
    """Get algorithm class by name."""
    if name not in ALGORITHM_REGISTRY:
        raise ValueError(f"Unknown algorithm: {name}. Available: {list(ALGORITHM_REGISTRY.keys())}")
    return ALGORITHM_REGISTRY[name]


def list_algorithms() -> list:
    """List all available algorithms with their info."""
    return [
        {
            "name": name,
            "description": cls.description,
            "default_params": cls.default_params,
            "param_schema": cls.get_param_schema(),
        }
        for name, cls in ALGORITHM_REGISTRY.items()
    ]


__all__ = [
    "BaseRecommender",
    "RecommendationResult",
    "CollaborativeFilteringRecommender",
    "ContentBasedRecommender",
    "MatrixFactorizationRecommender",
    "PopularItemsRecommender",
    "ALGORITHM_REGISTRY",
    "get_algorithm",
    "list_algorithms",
]
