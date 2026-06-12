from functools import lru_cache

from app.application.services.admin_service import AdminService
from app.application.services.auth_service import AuthService
from app.application.services.department_service import DepartmentService
from app.application.services.event_service import EventService
from app.application.services.notification_service import NotificationService
from app.application.services.room_service import RoomService
from app.config.settings import Settings, get_settings
from app.infrastructure.db.connection import SqlServerConnectionFactory
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


@lru_cache
def get_connection_factory() -> SqlServerConnectionFactory:
    settings: Settings = get_settings()
    return SqlServerConnectionFactory(settings)


@lru_cache
def get_repository() -> BookingRepository:
    return BookingRepository(get_connection_factory())


def get_auth_service() -> AuthService:
    return AuthService(get_repository())


def get_admin_service() -> AdminService:
    return AdminService(get_repository())


def get_department_service() -> DepartmentService:
    return DepartmentService(get_repository())


def get_room_service() -> RoomService:
    return RoomService(get_repository())


def get_event_service() -> EventService:
    return EventService(get_repository())


def get_notification_service() -> NotificationService:
    return NotificationService(get_repository())
