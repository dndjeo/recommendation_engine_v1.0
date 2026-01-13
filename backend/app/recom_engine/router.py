from fastapi import APIRouter

from app.recom_engine.api.training import router as training_router
from app.recom_engine.api.models import router as models_router
from app.recom_engine.api.recommend import router as recommend_router
from app.recom_engine.api.algorithms import router as algorithms_router

router = APIRouter()

router.include_router(training_router)
router.include_router(models_router)
router.include_router(recommend_router)
router.include_router(algorithms_router)
