from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ItemCreate(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255, description="외부 시스템 ID")
    name: str = Field(..., min_length=1, max_length=500, description="아이템 이름")
    category: Optional[str] = Field(None, max_length=100, description="카테고리")
    metadata: Optional[Dict[str, Any]] = Field(None, description="메타데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "external_id": "movie_001",
                "name": "인셉션",
                "category": "SF",
                "metadata": {
                    "genre": ["SF", "액션", "스릴러"],
                    "year": 2010,
                    "director": "크리스토퍼 놀란"
                }
            }
        }


class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    category: Optional[str] = Field(None, max_length=100)
    metadata: Optional[Dict[str, Any]] = None


class ItemResponse(BaseModel):
    id: UUID
    service_id: UUID
    external_id: str
    name: str
    category: Optional[str]
    metadata: Optional[Dict[str, Any]] = Field(None, validation_alias="meta_data")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ItemListResponse(BaseModel):
    items: List[ItemResponse]
    total: int
    page: int
    size: int
    pages: int


class ItemBulkCreate(BaseModel):
    items: List[ItemCreate] = Field(..., min_length=1, max_length=1000, description="아이템 목록 (최대 1000개)")
