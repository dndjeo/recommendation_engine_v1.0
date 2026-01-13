from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.service.router import router as service_router
from app.recom_engine.router import router as recom_engine_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="범용 추천서비스 엔진 API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.app_version}


# Include routers
app.include_router(service_router, prefix=settings.api_v1_prefix)
app.include_router(recom_engine_router, prefix=settings.api_v1_prefix)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
