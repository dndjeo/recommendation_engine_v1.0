from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from uuid import UUID

from app.database import get_db
from app.service.models import Service
from app.recom_engine.models import Model, ModelMetric
from app.recom_engine.schemas import (
    ModelResponse,
    ModelListResponse,
)
from app.common.exceptions import NotFoundException

router = APIRouter(prefix="/models", tags=["Models"])


@router.get("", response_model=ModelListResponse)
async def list_models(
    service_id: UUID = Query(None, description="서비스 ID 필터"),
    algorithm: str = Query(None, description="알고리즘 필터"),
    is_active: bool = Query(None, description="활성화 상태 필터"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """모델 목록 조회"""
    base_query = select(Model).options(selectinload(Model.metrics))

    if service_id:
        base_query = base_query.where(Model.service_id == service_id)
    if algorithm:
        base_query = base_query.where(Model.algorithm == algorithm)
    if is_active is not None:
        base_query = base_query.where(Model.is_active == is_active)

    # Count
    count_query = select(func.count()).select_from(
        select(Model).where(
            *([Model.service_id == service_id] if service_id else []),
            *([Model.algorithm == algorithm] if algorithm else []),
            *([Model.is_active == is_active] if is_active is not None else []),
        ).subquery()
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get models
    offset = (page - 1) * size
    query = base_query.offset(offset).limit(size).order_by(Model.created_at.desc())
    result = await db.execute(query)
    models = result.scalars().unique().all()

    return ModelListResponse(
        items=models,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )


@router.get("/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """모델 상세 조회"""
    query = select(Model).options(selectinload(Model.metrics)).where(Model.id == model_id)
    result = await db.execute(query)
    model = result.scalar_one_or_none()

    if not model:
        raise NotFoundException(f"Model with id '{model_id}' not found")

    return model


@router.post("/{model_id}/activate", response_model=ModelResponse)
async def activate_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """모델 활성화 (같은 서비스/알고리즘의 다른 모델은 비활성화)"""
    query = select(Model).options(selectinload(Model.metrics)).where(Model.id == model_id)
    result = await db.execute(query)
    model = result.scalar_one_or_none()

    if not model:
        raise NotFoundException(f"Model with id '{model_id}' not found")

    # Deactivate other models of same service and algorithm
    deactivate_query = select(Model).where(
        Model.service_id == model.service_id,
        Model.algorithm == model.algorithm,
        Model.id != model_id,
        Model.is_active == True
    )
    deactivate_result = await db.execute(deactivate_query)
    for other_model in deactivate_result.scalars():
        other_model.is_active = False

    # Activate this model
    model.is_active = True
    await db.commit()
    await db.refresh(model)

    return model


@router.delete("/{model_id}", status_code=204)
async def delete_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """모델 삭제"""
    query = select(Model).where(Model.id == model_id)
    result = await db.execute(query)
    model = result.scalar_one_or_none()

    if not model:
        raise NotFoundException(f"Model with id '{model_id}' not found")

    # Delete model file if exists
    if model.file_path:
        import os
        if os.path.exists(model.file_path):
            os.remove(model.file_path)

    await db.delete(model)
    await db.commit()


@router.get("/services/{service_id}", response_model=ModelListResponse)
async def list_models_by_service(
    service_id: UUID,
    algorithm: str = Query(None, description="알고리즘 필터"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """특정 서비스의 모델 목록 조회"""
    # Verify service exists
    service_query = select(Service).where(Service.id == service_id)
    service_result = await db.execute(service_query)
    if not service_result.scalar_one_or_none():
        raise NotFoundException(f"Service with id '{service_id}' not found")

    base_query = select(Model).options(selectinload(Model.metrics)).where(
        Model.service_id == service_id
    )

    if algorithm:
        base_query = base_query.where(Model.algorithm == algorithm)

    # Count
    count_query = select(func.count(Model.id)).where(
        Model.service_id == service_id,
        *([Model.algorithm == algorithm] if algorithm else [])
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get models
    offset = (page - 1) * size
    query = base_query.offset(offset).limit(size).order_by(Model.created_at.desc())
    result = await db.execute(query)
    models = result.scalars().unique().all()

    return ModelListResponse(
        items=models,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )
