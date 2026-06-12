from fastapi import APIRouter, Depends

from app.api.dependencies import get_auth_service
from app.api.schemas import AuthLoginRequest
from app.application.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(payload: AuthLoginRequest, service: AuthService = Depends(get_auth_service)) -> dict:
    return service.login(payload.user_login)
