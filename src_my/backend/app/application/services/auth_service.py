from app.application.errors import NotFoundError
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class AuthService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def login(self, user_login: str) -> dict:
        user = self._repository.get_user_by_login(user_login)
        if user is None:
            raise NotFoundError("Пользователь с указанным логином не найден")
        return user
