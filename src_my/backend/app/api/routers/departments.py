from fastapi import APIRouter, Depends

from app.api.dependencies import get_department_service
from app.application.services.department_service import DepartmentService

router = APIRouter(prefix="/departments", tags=["departments"])


@router.get("")
def list_departments(service: DepartmentService = Depends(get_department_service)) -> list[dict]:
    return service.list_departments()

