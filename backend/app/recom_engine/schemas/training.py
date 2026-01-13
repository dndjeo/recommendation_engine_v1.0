from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class TrainingJobCreate(BaseModel):
    service_id: UUID = Field(..., description="서비스 ID")
    algorithm: str = Field(..., description="사용할 알고리즘 (collaborative, content_based, matrix_factorization, popular)")
    parameters: Optional[Dict[str, Any]] = Field(None, description="알고리즘 파라미터")

    class Config:
        json_schema_extra = {
            "example": {
                "service_id": "123e4567-e89b-12d3-a456-426614174000",
                "algorithm": "collaborative",
                "parameters": {
                    "method": "item",
                    "k_neighbors": 20
                }
            }
        }


class TrainingJobResponse(BaseModel):
    id: UUID
    service_id: UUID
    algorithm: str
    parameters: Optional[Dict[str, Any]]
    status: str
    progress: float
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class TrainingJobListResponse(BaseModel):
    items: List[TrainingJobResponse]
    total: int
    page: int
    size: int
    pages: int
