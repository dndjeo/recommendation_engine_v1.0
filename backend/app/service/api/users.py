from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from typing import List
from uuid import UUID

from app.database import get_db
from app.service.models import Service, User
from app.service.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserBulkCreate,
)
from app.common.exceptions import NotFoundException, ConflictException

router = APIRouter(prefix="/services/{service_id}/users", tags=["Users"])


async def get_service_or_404(service_id: UUID, db: AsyncSession) -> Service:
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")
    return service


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    service_id: UUID,
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """사용자 생성"""
    await get_service_or_404(service_id, db)

    user = User(
        service_id=service_id,
        external_id=user_in.external_id,
        meta_data=user_in.metadata,
    )

    try:
        db.add(user)
        await db.commit()
        await db.refresh(user)
    except IntegrityError:
        await db.rollback()
        raise ConflictException(f"User with external_id '{user_in.external_id}' already exists in this service")

    return user


@router.post("/bulk", response_model=dict, status_code=201)
async def create_users_bulk(
    service_id: UUID,
    bulk_in: UserBulkCreate,
    db: AsyncSession = Depends(get_db)
):
    """사용자 벌크 생성"""
    await get_service_or_404(service_id, db)

    created = 0
    errors = []

    for user_data in bulk_in.users:
        user = User(
            service_id=service_id,
            external_id=user_data.external_id,
            meta_data=user_data.metadata,
        )
        try:
            db.add(user)
            await db.flush()
            created += 1
        except IntegrityError:
            await db.rollback()
            errors.append(f"User '{user_data.external_id}' already exists")

    await db.commit()

    return {
        "created": created,
        "errors": errors,
        "total": len(bulk_in.users)
    }


@router.get("", response_model=UserListResponse)
async def list_users(
    service_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """사용자 목록 조회"""
    await get_service_or_404(service_id, db)

    # Count
    count_query = select(func.count(User.id)).where(User.service_id == service_id)
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get users
    offset = (page - 1) * size
    query = select(User).where(User.service_id == service_id).offset(offset).limit(size).order_by(User.created_at.desc())
    result = await db.execute(query)
    users = result.scalars().all()

    return UserListResponse(
        items=users,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    service_id: UUID,
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """사용자 상세 조회"""
    await get_service_or_404(service_id, db)

    query = select(User).where(User.id == user_id, User.service_id == service_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundException(f"User with id '{user_id}' not found")

    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    service_id: UUID,
    user_id: UUID,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """사용자 수정"""
    await get_service_or_404(service_id, db)

    query = select(User).where(User.id == user_id, User.service_id == service_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundException(f"User with id '{user_id}' not found")

    update_data = user_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "metadata":
            field = "meta_data"
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return user


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    service_id: UUID,
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """사용자 삭제"""
    await get_service_or_404(service_id, db)

    query = select(User).where(User.id == user_id, User.service_id == service_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundException(f"User with id '{user_id}' not found")

    await db.delete(user)
    await db.commit()
