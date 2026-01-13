from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID

from app.database import get_db
from app.service.models import Service, User, Item, Interaction
from app.service.schemas import (
    InteractionCreate,
    InteractionResponse,
    InteractionListResponse,
    InteractionBulkCreate,
)
from app.common.exceptions import NotFoundException, BadRequestException

router = APIRouter(prefix="/services/{service_id}/interactions", tags=["Interactions"])


async def get_service_or_404(service_id: UUID, db: AsyncSession) -> Service:
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")
    return service


async def get_user_by_external_id(service_id: UUID, external_id: str, db: AsyncSession) -> Optional[User]:
    query = select(User).where(User.service_id == service_id, User.external_id == external_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_item_by_external_id(service_id: UUID, external_id: str, db: AsyncSession) -> Optional[Item]:
    query = select(Item).where(Item.service_id == service_id, Item.external_id == external_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


@router.post("", response_model=InteractionResponse, status_code=201)
async def create_interaction(
    service_id: UUID,
    interaction_in: InteractionCreate,
    db: AsyncSession = Depends(get_db)
):
    """상호작용 생성"""
    await get_service_or_404(service_id, db)

    # Validate user exists
    user = await get_user_by_external_id(service_id, interaction_in.user_external_id, db)
    if not user:
        raise BadRequestException(f"User with external_id '{interaction_in.user_external_id}' not found")

    # Validate item exists
    item = await get_item_by_external_id(service_id, interaction_in.item_external_id, db)
    if not item:
        raise BadRequestException(f"Item with external_id '{interaction_in.item_external_id}' not found")

    interaction = Interaction(
        service_id=service_id,
        user_external_id=interaction_in.user_external_id,
        item_external_id=interaction_in.item_external_id,
        interaction_type=interaction_in.interaction_type,
        value=interaction_in.value,
        meta_data=interaction_in.metadata,
    )

    db.add(interaction)
    await db.commit()
    await db.refresh(interaction)

    return interaction


@router.post("/bulk", response_model=dict, status_code=201)
async def create_interactions_bulk(
    service_id: UUID,
    bulk_in: InteractionBulkCreate,
    db: AsyncSession = Depends(get_db)
):
    """상호작용 벌크 생성"""
    await get_service_or_404(service_id, db)

    # Cache for user and item validation
    user_cache = {}
    item_cache = {}

    created = 0
    errors = []

    for idx, interaction_data in enumerate(bulk_in.interactions):
        # Validate user exists (with cache)
        if interaction_data.user_external_id not in user_cache:
            user = await get_user_by_external_id(service_id, interaction_data.user_external_id, db)
            user_cache[interaction_data.user_external_id] = user is not None

        if not user_cache[interaction_data.user_external_id]:
            errors.append(f"[{idx}] User '{interaction_data.user_external_id}' not found")
            continue

        # Validate item exists (with cache)
        if interaction_data.item_external_id not in item_cache:
            item = await get_item_by_external_id(service_id, interaction_data.item_external_id, db)
            item_cache[interaction_data.item_external_id] = item is not None

        if not item_cache[interaction_data.item_external_id]:
            errors.append(f"[{idx}] Item '{interaction_data.item_external_id}' not found")
            continue

        interaction = Interaction(
            service_id=service_id,
            user_external_id=interaction_data.user_external_id,
            item_external_id=interaction_data.item_external_id,
            interaction_type=interaction_data.interaction_type,
            value=interaction_data.value,
            meta_data=interaction_data.metadata,
        )

        db.add(interaction)
        created += 1

    await db.commit()

    return {
        "created": created,
        "errors": errors,
        "total": len(bulk_in.interactions)
    }


@router.get("", response_model=InteractionListResponse)
async def list_interactions(
    service_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user_external_id: str = Query(None, description="사용자 외부 ID 필터"),
    item_external_id: str = Query(None, description="아이템 외부 ID 필터"),
    interaction_type: str = Query(None, description="상호작용 유형 필터"),
    db: AsyncSession = Depends(get_db)
):
    """상호작용 목록 조회"""
    await get_service_or_404(service_id, db)

    # Base query
    base_query = select(Interaction).where(Interaction.service_id == service_id)

    if user_external_id:
        base_query = base_query.where(Interaction.user_external_id == user_external_id)
    if item_external_id:
        base_query = base_query.where(Interaction.item_external_id == item_external_id)
    if interaction_type:
        base_query = base_query.where(Interaction.interaction_type == interaction_type)

    # Count
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get interactions
    offset = (page - 1) * size
    query = base_query.offset(offset).limit(size).order_by(Interaction.created_at.desc())
    result = await db.execute(query)
    interactions = result.scalars().all()

    return InteractionListResponse(
        items=interactions,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )
