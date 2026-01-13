import os
import asyncio
from datetime import datetime
from uuid import UUID
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.config import settings
from app.recom_engine.algorithms import get_algorithm, BaseRecommender
from app.recom_engine.core.data_loader import DataLoader
from app.recom_engine.models import TrainingJob, Model, ModelMetric


class Trainer:
    """모델 학습 관리자"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.executor = ThreadPoolExecutor(max_workers=2)

    async def create_training_job(
        self,
        service_id: UUID,
        algorithm: str,
        parameters: Dict[str, Any] = None
    ) -> TrainingJob:
        """새 학습 작업 생성"""
        job = TrainingJob(
            service_id=service_id,
            algorithm=algorithm,
            parameters=parameters or {},
            status="pending",
        )

        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)

        return job

    async def start_training(self, job_id: UUID) -> None:
        """학습 시작 (비동기)"""
        # Update job status
        query = select(TrainingJob).where(TrainingJob.id == job_id)
        result = await self.db.execute(query)
        job = result.scalar_one_or_none()

        if not job:
            raise ValueError(f"Training job {job_id} not found")

        job.status = "running"
        job.started_at = datetime.utcnow()
        await self.db.commit()

        # Run training in thread pool
        loop = asyncio.get_event_loop()
        try:
            model_path, metrics = await loop.run_in_executor(
                self.executor,
                self._train_sync,
                job.service_id,
                job.algorithm,
                job.parameters or {},
            )

            # Training completed - save model
            await self._save_model(job, model_path, metrics)

            job.status = "completed"
            job.progress = 100.0
            job.completed_at = datetime.utcnow()

        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()

        await self.db.commit()

    def _train_sync(
        self,
        service_id: UUID,
        algorithm: str,
        parameters: Dict[str, Any]
    ) -> tuple:
        """동기 학습 (별도 스레드에서 실행)"""
        # Load data
        with DataLoader() as loader:
            interactions, items, users = loader.load_training_data(service_id)

        if interactions.empty:
            raise ValueError("No interaction data available for training")

        # Get algorithm class and instantiate
        algorithm_cls = get_algorithm(algorithm)
        recommender: BaseRecommender = algorithm_cls(parameters)

        # Train
        recommender.fit(interactions, items, users)

        # Save model file
        model_dir = os.path.join(settings.model_storage_path, str(service_id))
        os.makedirs(model_dir, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        model_filename = f"{algorithm}_{timestamp}.pkl"
        model_path = os.path.join(model_dir, model_filename)

        recommender.save(model_path)

        # Calculate metrics
        metrics = self._calculate_metrics(recommender, interactions)

        return model_path, metrics

    def _calculate_metrics(
        self,
        recommender: BaseRecommender,
        interactions
    ) -> Dict[str, float]:
        """모델 성능 지표 계산"""
        metrics = {}

        try:
            # Basic metrics
            unique_users = interactions['user_id'].nunique()
            unique_items = interactions['item_id'].nunique()

            metrics["num_users"] = float(unique_users)
            metrics["num_items"] = float(unique_items)
            metrics["num_interactions"] = float(len(interactions))
            metrics["density"] = float(len(interactions)) / (unique_users * unique_items) if unique_users and unique_items else 0

            # Sample coverage (what % of items can be recommended)
            sample_users = interactions['user_id'].unique()[:min(100, len(interactions['user_id'].unique()))]
            recommended_items = set()

            for user_id in sample_users:
                try:
                    recs = recommender.recommend(user_id, top_k=10)
                    recommended_items.update([r.item_id for r in recs])
                except:
                    pass

            metrics["coverage"] = len(recommended_items) / unique_items if unique_items else 0

        except Exception as e:
            metrics["error"] = str(e)

        return metrics

    async def _save_model(
        self,
        job: TrainingJob,
        model_path: str,
        metrics: Dict[str, float]
    ) -> Model:
        """학습된 모델 저장"""
        # Get next version number
        query = select(func.max(Model.version)).where(
            Model.service_id == job.service_id,
            Model.algorithm == job.algorithm
        )
        result = await self.db.execute(query)
        max_version = result.scalar() or 0
        new_version = max_version + 1

        # Create model record
        model = Model(
            service_id=job.service_id,
            training_job_id=job.id,
            algorithm=job.algorithm,
            version=new_version,
            file_path=model_path,
            is_active=False,
        )

        self.db.add(model)
        await self.db.flush()

        # Save metrics
        for metric_name, metric_value in metrics.items():
            if isinstance(metric_value, (int, float)):
                metric = ModelMetric(
                    model_id=model.id,
                    metric_name=metric_name,
                    metric_value=float(metric_value),
                )
                self.db.add(metric)

        await self.db.commit()
        return model

    async def get_job_status(self, job_id: UUID) -> Optional[TrainingJob]:
        """학습 작업 상태 조회"""
        query = select(TrainingJob).where(TrainingJob.id == job_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
