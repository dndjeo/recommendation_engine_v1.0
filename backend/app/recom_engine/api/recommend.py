from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from typing import List, Optional

from app.database import get_db
from app.service.models import Service
from app.recom_engine.schemas import RecommendationResponse, RecommendationItemResponse
from app.recom_engine.core.predictor import Predictor
from app.common.exceptions import NotFoundException

router = APIRouter(prefix="/recommend", tags=["Recommendations"])


async def get_service_or_404(service_id: UUID, db: AsyncSession) -> Service:
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")
    return service


@router.get("/{service_id}/users/{user_external_id}", response_model=RecommendationResponse)
async def recommend_for_user(
    service_id: UUID,
    user_external_id: str,
    algorithm: str = Query(None, description="사용할 알고리즘"),
    top_k: int = Query(10, ge=1, le=100, description="추천 아이템 수"),
    exclude_items: str = Query(None, description="제외할 아이템 ID (콤마 구분)"),
    db: AsyncSession = Depends(get_db)
):
    """사용자에게 아이템 추천"""
    await get_service_or_404(service_id, db)

    predictor = Predictor(db)

    exclude_list = None
    if exclude_items:
        exclude_list = [item.strip() for item in exclude_items.split(",")]

    results = await predictor.recommend_for_user(
        service_id=service_id,
        user_id=user_external_id,
        algorithm=algorithm,
        top_k=top_k,
        exclude_items=exclude_list,
    )

    # Get model info for response
    model = await predictor.get_active_model(service_id, algorithm)
    if not model:
        model = await predictor.get_latest_model(service_id, algorithm)

    return RecommendationResponse(
        user_id=user_external_id,
        recommendations=[
            RecommendationItemResponse(
                item_id=r.item_id,
                score=r.score,
                metadata=r.metadata,
            )
            for r in results
        ],
        algorithm=model.algorithm if model else None,
        model_version=model.version if model else None,
    )


@router.get("/{service_id}/items/{item_external_id}/similar", response_model=RecommendationResponse)
async def get_similar_items(
    service_id: UUID,
    item_external_id: str,
    algorithm: str = Query(None, description="사용할 알고리즘"),
    top_k: int = Query(10, ge=1, le=100, description="추천 아이템 수"),
    db: AsyncSession = Depends(get_db)
):
    """유사한 아이템 추천"""
    await get_service_or_404(service_id, db)

    predictor = Predictor(db)

    results = await predictor.get_similar_items(
        service_id=service_id,
        item_id=item_external_id,
        algorithm=algorithm,
        top_k=top_k,
    )

    model = await predictor.get_active_model(service_id, algorithm)
    if not model:
        model = await predictor.get_latest_model(service_id, algorithm)

    return RecommendationResponse(
        item_id=item_external_id,
        recommendations=[
            RecommendationItemResponse(
                item_id=r.item_id,
                score=r.score,
                metadata=r.metadata,
            )
            for r in results
        ],
        algorithm=model.algorithm if model else None,
        model_version=model.version if model else None,
    )


@router.get("/{service_id}/popular", response_model=RecommendationResponse)
async def get_popular_items(
    service_id: UUID,
    top_k: int = Query(10, ge=1, le=100, description="추천 아이템 수"),
    db: AsyncSession = Depends(get_db)
):
    """인기 아이템 조회"""
    await get_service_or_404(service_id, db)

    predictor = Predictor(db)

    results = await predictor.get_popular_items(
        service_id=service_id,
        top_k=top_k,
    )

    return RecommendationResponse(
        recommendations=[
            RecommendationItemResponse(
                item_id=r.item_id,
                score=r.score,
                metadata=r.metadata,
            )
            for r in results
        ],
        algorithm="popular",
    )
