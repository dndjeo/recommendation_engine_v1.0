from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from typing import List
from uuid import UUID

from app.database import get_db
from app.service.models import Service
from app.service.schemas import (
    ServiceCreate,
    ServiceUpdate,
    ServiceResponse,
    ServiceListResponse,
)
from app.common.exceptions import NotFoundException, ConflictException

router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServiceResponse, status_code=201)
async def create_service(
    service_in: ServiceCreate,
    db: AsyncSession = Depends(get_db)
):
    """새로운 서비스(도메인) 생성"""
    service = Service(
        name=service_in.name,
        code=service_in.code,
        description=service_in.description,
        item_label=service_in.item_label,
        user_label=service_in.user_label,
        meta_data_schema=service_in.meta_data_schema,
    )

    try:
        db.add(service)
        await db.commit()
        await db.refresh(service)
    except IntegrityError:
        await db.rollback()
        raise ConflictException(f"Service with code '{service_in.code}' already exists")

    return service


@router.get("", response_model=ServiceListResponse)
async def list_services(
    page: int = Query(1, ge=1, description="페이지 번호"),
    size: int = Query(20, ge=1, le=100, description="페이지 크기"),
    db: AsyncSession = Depends(get_db)
):
    """서비스 목록 조회"""
    # Count total
    count_query = select(func.count(Service.id))
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get items
    offset = (page - 1) * size
    query = select(Service).offset(offset).limit(size).order_by(Service.created_at.desc())
    result = await db.execute(query)
    services = result.scalars().all()

    return ServiceListResponse(
        items=services,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )


@router.get("/{service_id}", response_model=ServiceResponse)
async def get_service(
    service_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """서비스 상세 조회"""
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()

    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")

    return service


@router.put("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: UUID,
    service_in: ServiceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """서비스 수정"""
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()

    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")

    update_data = service_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "metadata_schema":
            field = "meta_data_schema"
        setattr(service, field, value)

    await db.commit()
    await db.refresh(service)

    return service


@router.delete("/{service_id}", status_code=204)
async def delete_service(
    service_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """서비스 삭제 (관련 데이터 모두 삭제됨)"""
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()

    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")

    await db.delete(service)
    await db.commit()
