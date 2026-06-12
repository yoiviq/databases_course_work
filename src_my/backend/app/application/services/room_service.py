from app.application.errors import NotFoundError
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class RoomService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def list_rooms(self) -> list[dict]:
        return self._repository.list_rooms()

    def list_equipment(self) -> list[dict]:
        return self._repository.list_equipment()

    def list_access_rules(self, *, room_id: int) -> list[dict]:
        room = self._repository.get_room_by_id(room_id)
        if room is None:
            raise NotFoundError("Аудитория не найдена")
        return self._repository.list_room_access_rules(room_id=room_id)
