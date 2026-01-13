from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from typing import List
from uuid import UUID

from app.database import get_db
from app.service.models import Service, Item
from app.service.schemas import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemListResponse,
    ItemBulkCreate,
)
from app.common.exceptions import NotFoundException, ConflictException

router = APIRouter(prefix="/services/{service_id}/items", tags=["Items"])


async def get_service_or_404(service_id: UUID, db: AsyncSession) -> Service:
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")
    return service


@router.post("", response_model=ItemResponse, status_code=201)
async def create_item(
    service_id: UUID,
    item_in: ItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """아이템 생성"""
    await get_service_or_404(service_id, db)

    item = Item(
        service_id=service_id,
        external_id=item_in.external_id,
        name=item_in.name,
        category=item_in.category,
        meta_data=item_in.metadata,
    )

    try:
        db.add(item)
        await db.commit()
        await db.refresh(item)
    except IntegrityError:
        await db.rollback()
        raise ConflictException(f"Item with external_id '{item_in.external_id}' already exists in this service")

    return item


@router.post("/bulk", response_model=dict, status_code=201)
async def create_items_bulk(
    service_id: UUID,
    bulk_in: ItemBulkCreate,
    db: AsyncSession = Depends(get_db)
):
    """아이템 벌크 생성"""
    await get_service_or_404(service_id, db)

    created = 0
    errors = []

    for item_data in bulk_in.items:
        item = Item(
            service_id=service_id,
            external_id=item_data.external_id,
            name=item_data.name,
            category=item_data.category,
            meta_data=item_data.metadata,
        )
        try:
            db.add(item)
            await db.flush()
            created += 1
        except IntegrityError:
            await db.rollback()
            errors.append(f"Item '{item_data.external_id}' already exists")

    await db.commit()

    return {
        "created": created,
        "errors": errors,
        "total": len(bulk_in.items)
    }


@router.get("", response_model=ItemListResponse)
async def list_items(
    service_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: str = Query(None, description="카테고리 필터"),
    db: AsyncSession = Depends(get_db)
):
    """아이템 목록 조회"""
    await get_service_or_404(service_id, db)

    # Base query
    base_query = select(Item).where(Item.service_id == service_id)

    if category:
        base_query = base_query.where(Item.category == category)

    # Count
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get items
    offset = (page - 1) * size
    query = base_query.offset(offset).limit(size).order_by(Item.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    return ItemListResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    service_id: UUID,
    item_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """아이템 상세 조회"""
    await get_service_or_404(service_id, db)

    query = select(Item).where(Item.id == item_id, Item.service_id == service_id)
    result = await db.execute(query)
    item = result.scalar_one_or_none()

    if not item:
        raise NotFoundException(f"Item with id '{item_id}' not found")

    return item


@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    service_id: UUID,
    item_id: UUID,
    item_in: ItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """아이템 수정"""
    await get_service_or_404(service_id, db)

    query = select(Item).where(Item.id == item_id, Item.service_id == service_id)
    result = await db.execute(query)
    item = result.scalar_one_or_none()

    if not item:
        raise NotFoundException(f"Item with id '{item_id}' not found")

    update_data = item_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "metadata":
            field = "meta_data"
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)

    return item


@router.delete("/{item_id}", status_code=204)
async def delete_item(
    service_id: UUID,
    item_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """아이템 삭제"""
    await get_service_or_404(service_id, db)

    query = select(Item).where(Item.id == item_id, Item.service_id == service_id)
    result = await db.execute(query)
    item = result.scalar_one_or_none()

    if not item:
        raise NotFoundException(f"Item with id '{item_id}' not found")

    await db.delete(item)
    await db.commit()
