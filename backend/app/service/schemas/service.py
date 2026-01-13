from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ServiceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="서비스 이름")
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[a-z0-9_]+$", description="서비스 코드 (영문 소문자, 숫자, 언더스코어)")
    description: Optional[str] = Field(None, description="서비스 설명")
    item_label: Optional[str] = Field("아이템", max_length=50, description="아이템 라벨")
    user_label: Optional[str] = Field("사용자", max_length=50, description="사용자 라벨")
    metadata_schema: Optional[Dict[str, Any]] = Field(None, description="메타데이터 스키마 정의")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "영화 추천 서비스",
                "code": "movie_service",
                "description": "넷플릭스 스타일 영화 추천",
                "item_label": "영화",
                "user_label": "시청자",
                "metadata_schema": {
                    "fields": [
                        {"name": "genre", "type": "array", "label": "장르"},
                        {"name": "year", "type": "number", "label": "개봉년도"}
                    ],
                    "features": ["genre", "year"]
                }
            }
        }


class ServiceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    item_label: Optional[str] = Field(None, max_length=50)
    user_label: Optional[str] = Field(None, max_length=50)
    metadata_schema: Optional[Dict[str, Any]] = None


class ServiceResponse(BaseModel):
    id: UUID
    name: str
    code: str
    description: Optional[str] = None
    item_label: str
    user_label: str
    metadata_schema: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class ServiceListResponse(BaseModel):
    items: List[ServiceResponse]
    total: int
    page: int
    size: int
    pages: int
