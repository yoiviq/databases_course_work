from fastapi import APIRouter, Depends

from app.api.dependencies import get_notification_service
from app.application.services.notification_service import NotificationService

router = APIRouter(tags=["notifications"])


@router.get("/users/{user_id}/notifications")
def list_notifications(
    user_id: int,
    service: NotificationService = Depends(get_notification_service),
) -> list[dict]:
    return service.list_notifications(user_id)


@router.delete("/notifications/{notification_id}")
def delete_notification(
    notification_id: int,
    user_id: int,
    service: NotificationService = Depends(get_notification_service),
) -> dict:
    return service.delete(user_id=user_id, notification_id=notification_id)
