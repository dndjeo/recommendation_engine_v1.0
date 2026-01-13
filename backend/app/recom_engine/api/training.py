from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID

from app.database import get_db
from app.service.models import Service
from app.recom_engine.models import TrainingJob
from app.recom_engine.schemas import (
    TrainingJobCreate,
    TrainingJobResponse,
    TrainingJobListResponse,
)
from app.recom_engine.core.trainer import Trainer
from app.recom_engine.algorithms import ALGORITHM_REGISTRY
from app.common.exceptions import NotFoundException, BadRequestException

router = APIRouter(prefix="/training", tags=["Training"])


async def get_service_or_404(service_id: UUID, db: AsyncSession) -> Service:
    query = select(Service).where(Service.id == service_id)
    result = await db.execute(query)
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundException(f"Service with id '{service_id}' not found")
    return service


@router.post("/jobs", response_model=TrainingJobResponse, status_code=201)
async def create_training_job(
    job_in: TrainingJobCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """새 학습 작업 생성 및 시작"""
    # Validate service exists
    await get_service_or_404(job_in.service_id, db)

    # Validate algorithm
    if job_in.algorithm not in ALGORITHM_REGISTRY:
        raise BadRequestException(
            f"Unknown algorithm: {job_in.algorithm}. "
            f"Available: {list(ALGORITHM_REGISTRY.keys())}"
        )

    # Create training job
    trainer = Trainer(db)
    job = await trainer.create_training_job(
        service_id=job_in.service_id,
        algorithm=job_in.algorithm,
        parameters=job_in.parameters,
    )

    # Start training in background
    background_tasks.add_task(run_training, job.id)

    return job


async def run_training(job_id: UUID):
    """백그라운드 학습 실행"""
    from app.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        trainer = Trainer(db)
        await trainer.start_training(job_id)


@router.get("/jobs", response_model=TrainingJobListResponse)
async def list_training_jobs(
    service_id: UUID = Query(None, description="서비스 ID 필터"),
    status: str = Query(None, description="상태 필터 (pending, running, completed, failed)"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """학습 작업 목록 조회"""
    base_query = select(TrainingJob)

    if service_id:
        base_query = base_query.where(TrainingJob.service_id == service_id)
    if status:
        base_query = base_query.where(TrainingJob.status == status)

    # Count
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get jobs
    offset = (page - 1) * size
    query = base_query.offset(offset).limit(size).order_by(TrainingJob.created_at.desc())
    result = await db.execute(query)
    jobs = result.scalars().all()

    return TrainingJobListResponse(
        items=jobs,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size if total > 0 else 0
    )


@router.get("/jobs/{job_id}", response_model=TrainingJobResponse)
async def get_training_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """학습 작업 상세 조회"""
    query = select(TrainingJob).where(TrainingJob.id == job_id)
    result = await db.execute(query)
    job = result.scalar_one_or_none()

    if not job:
        raise NotFoundException(f"Training job with id '{job_id}' not found")

    return job


@router.delete("/jobs/{job_id}", status_code=204)
async def cancel_training_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """학습 작업 취소/삭제"""
    query = select(TrainingJob).where(TrainingJob.id == job_id)
    result = await db.execute(query)
    job = result.scalar_one_or_none()

    if not job:
        raise NotFoundException(f"Training job with id '{job_id}' not found")

    # Can only cancel pending jobs
    if job.status == "running":
        raise BadRequestException("Cannot cancel a running job")

    await db.delete(job)
    await db.commit()
