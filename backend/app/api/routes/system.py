from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("/")
async def root():
    return {"message": f"{settings.APP_NAME} Backend", "status": "running"}


@router.get("/health")
async def health():
    return {"status": "healthy"}
