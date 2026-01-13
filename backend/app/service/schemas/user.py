from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class UserCreate(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255, description="외부 시스템 사용자 ID")
    metadata: Optional[Dict[str, Any]] = Field(None, description="사용자 메타데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "external_id": "user_12345",
                "metadata": {
                    "age_group": "20대",
                    "gender": "M",
                    "preferences": ["액션", "SF"]
                }
            }
        }


class UserUpdate(BaseModel):
    metadata: Optional[Dict[str, Any]] = None


class UserResponse(BaseModel):
    id: UUID
    service_id: UUID
    external_id: str
    metadata: Optional[Dict[str, Any]] = Field(None, validation_alias="meta_data")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    items: List[UserResponse]
    total: int
    page: int
    size: int
    pages: int


class UserBulkCreate(BaseModel):
    users: List[UserCreate] = Field(..., min_length=1, max_length=1000, description="사용자 목록 (최대 1000개)")
