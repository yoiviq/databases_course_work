from fastapi import APIRouter, Depends

from app.api.dependencies import get_admin_service
from app.api.schemas import UserCreateRequest, UserDepartmentRoleCreateRequest
from app.application.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(service: AdminService = Depends(get_admin_service)) -> list[dict]:
    return service.list_users()


@router.post("/users")
def create_user(payload: UserCreateRequest, service: AdminService = Depends(get_admin_service)) -> dict:
    return service.create_user(
        user_login=payload.user_login,
        user_fullname=payload.user_fullname,
        user_email=payload.user_email,
        user_phone=payload.user_phone,
    )


@router.post("/users/{user_id}/department-roles")
def assign_department_role(
    user_id: int,
    payload: UserDepartmentRoleCreateRequest,
    service: AdminService = Depends(get_admin_service),
) -> dict:
    return service.assign_department_role(
        user_id=user_id,
        dept_id=payload.dept_id,
        role_in_dept=payload.role_in_dept,
    )


@router.get("/users/{user_id}/department-roles")
def list_user_department_roles(user_id: int, service: AdminService = Depends(get_admin_service)) -> list[dict]:
    return service.list_user_department_roles(user_id=user_id)


@router.delete("/users/{user_id}/department-roles/{user_dept_role_id}")
def delete_department_role(
    user_id: int,
    user_dept_role_id: int,
    service: AdminService = Depends(get_admin_service),
) -> dict:
    return service.delete_user_department_role(
        user_id=user_id,
        user_dept_role_id=user_dept_role_id,
    )
