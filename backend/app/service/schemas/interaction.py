from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class InteractionCreate(BaseModel):
    user_external_id: str = Field(..., description="사용자 외부 ID")
    item_external_id: str = Field(..., description="아이템 외부 ID")
    interaction_type: str = Field(..., min_length=1, max_length=50, description="상호작용 유형 (view, click, rate, purchase 등)")
    value: Optional[float] = Field(None, description="상호작용 값 (평점, 수량 등)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="추가 메타데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "user_external_id": "user_12345",
                "item_external_id": "movie_001",
                "interaction_type": "rate",
                "value": 4.5,
                "metadata": {
                    "device": "mobile",
                    "session_id": "sess_abc123"
                }
            }
        }


class InteractionResponse(BaseModel):
    id: UUID
    service_id: UUID
    user_external_id: str
    item_external_id: str
    interaction_type: str
    value: Optional[float]
    metadata: Optional[Dict[str, Any]] = Field(None, validation_alias="meta_data")
    created_at: datetime

    class Config:
        from_attributes = True


class InteractionListResponse(BaseModel):
    items: List[InteractionResponse]
    total: int
    page: int
    size: int
    pages: int


class InteractionBulkCreate(BaseModel):
    interactions: List[InteractionCreate] = Field(..., min_length=1, max_length=10000, description="상호작용 목록 (최대 10000개)")
