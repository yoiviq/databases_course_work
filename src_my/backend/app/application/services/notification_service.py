from app.application.errors import NotFoundError
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class NotificationService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def list_notifications(self, user_id: int) -> list[dict]:
        return self._repository.list_notifications(user_id)

    def delete(self, *, user_id: int, notification_id: int) -> dict:
        deleted = self._repository.delete_notification(notification_id=notification_id, user_id=user_id)
        if not deleted:
            raise NotFoundError("Нет такого уведомления для данного пользователя")
        return {"notification_id": notification_id, "deleted": True}
