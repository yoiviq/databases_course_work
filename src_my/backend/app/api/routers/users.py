from fastapi import APIRouter, Depends

from app.api.dependencies import get_admin_service
from app.application.services.admin_service import AdminService

router = APIRouter(tags=["users"])


@router.get("/users/{user_id}/department-roles")
def list_user_department_roles(user_id: int, service: AdminService = Depends(get_admin_service)) -> list[dict]:
    return service.list_user_department_roles(user_id=user_id)

