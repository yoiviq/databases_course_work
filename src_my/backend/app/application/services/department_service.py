from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class DepartmentService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def list_departments(self) -> list[dict]:
        return self._repository.list_departments()
