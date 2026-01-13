from fastapi import APIRouter

from app.service.api.services import router as services_router
from app.service.api.items import router as items_router
from app.service.api.users import router as users_router
from app.service.api.interactions import router as interactions_router

router = APIRouter()

router.include_router(services_router)
router.include_router(items_router)
router.include_router(users_router)
router.include_router(interactions_router)
