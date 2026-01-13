from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class RecommendationItemResponse(BaseModel):
    item_id: str
    score: float
    metadata: Optional[Dict[str, Any]] = None


class RecommendationResponse(BaseModel):
    user_id: Optional[str] = None
    item_id: Optional[str] = None
    recommendations: List[RecommendationItemResponse]
    algorithm: Optional[str] = None
    model_version: Optional[int] = None


class AlgorithmInfo(BaseModel):
    name: str
    description: str
    default_params: Dict[str, Any]
    param_schema: Dict[str, Any]


class AlgorithmListResponse(BaseModel):
    algorithms: List[AlgorithmInfo]
