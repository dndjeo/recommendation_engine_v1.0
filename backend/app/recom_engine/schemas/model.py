from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class ModelMetricResponse(BaseModel):
    metric_name: str
    metric_value: float

    class Config:
        from_attributes = True


class ModelResponse(BaseModel):
    id: UUID
    service_id: UUID
    training_job_id: Optional[UUID]
    algorithm: str
    version: int
    file_path: Optional[str]
    is_active: bool
    created_at: datetime
    metrics: Optional[List[ModelMetricResponse]] = None

    class Config:
        from_attributes = True


class ModelListResponse(BaseModel):
    items: List[ModelResponse]
    total: int
    page: int
    size: int
    pages: int
