from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["Healthcheck"])


@router.get("", status_code=200)
async def health_check():
    """
    Verifica a saúde do backend.
    """
    return {"status": "ok", "message": "Backend operando normalmente!"}