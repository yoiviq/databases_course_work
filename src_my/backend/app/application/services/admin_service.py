import pyodbc

from app.application.errors import ConflictError, NotFoundError
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class AdminService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def list_users(self) -> list[dict]:
        return self._repository.list_users()

    def create_user(self, *, user_login: str, user_fullname: str, user_email: str, user_phone: str) -> dict:
        try:
            return self._repository.create_user(
                user_login=user_login,
                user_fullname=user_fullname,
                user_email=user_email,
                user_phone=user_phone,
            )
        except pyodbc.IntegrityError as error:
            raise ConflictError("Юзер с таким логином почтой или телефоном уже существует") from error

    def assign_department_role(self, *, user_id: int, dept_id: int, role_in_dept: str) -> dict:
        try:
            return self._repository.create_user_department_role(
                user_id=user_id,
                dept_id=dept_id,
                role_in_dept=role_in_dept,
            )
        except pyodbc.IntegrityError as error:
            raise ConflictError("Роль пользователя уже определена или нет таких ролей или подразделений") from error

    def list_user_department_roles(self, *, user_id: int) -> list[dict]:
        return self._repository.list_user_department_roles(user_id=user_id)

    def delete_user_department_role(self, *, user_id: int, user_dept_role_id: int) -> dict:
        try:
            deleted = self._repository.delete_user_department_role(
                user_id=user_id,
                user_dept_role_id=user_dept_role_id,
            )
        except ValueError as error:
            if "last admin role" in str(error).lower():
                raise ConflictError("Нельзя удалить единственного администратора системы") from error
            raise ConflictError("Нелья удалить назначенную роль") from error
        if not deleted:
            raise NotFoundError("Не найдено записи о роли пользователя")
        return {"user_id": user_id, "user_dept_role_id": user_dept_role_id, "deleted": True}

