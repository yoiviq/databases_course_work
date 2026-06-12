from enum import IntEnum


class UserRole(IntEnum):
    STUDENT = 1
    TEACHER = 2
    STAFF = 3
    ADMIN = 4


class DepartmentType(IntEnum):
    CHAIR = 1
    ADMINISTRATION = 2
    STRUCTURAL = 3


class RoomType(IntEnum):
    STUDY = 1
    LECTURE = 2
    MEETING = 3
    CONFERENCE = 4
    ASSEMBLY = 5


class EquipmentType(IntEnum):
    PROJECTOR = 1
    LAPTOP = 2
    MICROPHONE = 3


class EventType(IntEnum):
    STUDY = 1
    CONSULTATION = 2
    MEETING = 3
    CONFERENCE = 4
    PUBLIC = 5


class EventStatus(IntEnum):
    CREATED = 1
    ACTIVE = 2
    CANCELLED = 3
    COMPLETED = 4
    WAITING_BOOKING = 5


class BookingStatus(IntEnum):
    DRAFT = 1
    CONFIRMED = 2
    QUEUED = 3
    CANCELLED = 4
    COMPLETED = 5
    EXPIRED = 6


class AccessType(IntEnum):
    BOOKING_ALLOWED = 1
    VIEW_ONLY = 2


ROLE_ID_TO_NAME = {
    UserRole.STUDENT.value: "студент",
    UserRole.TEACHER.value: "преподаватель",
    UserRole.STAFF.value: "сотрудник",
    UserRole.ADMIN.value: "администратор",
}
ROLE_NAME_TO_ID = {v: k for k, v in ROLE_ID_TO_NAME.items()}


DEPARTMENT_TYPE_ID_TO_NAME = {
    DepartmentType.CHAIR.value: "кафедра",
    DepartmentType.ADMINISTRATION.value: "администрация",
    DepartmentType.STRUCTURAL.value: "структурное подразделение",
}
DEPARTMENT_TYPE_NAME_TO_ID = {v: k for k, v in DEPARTMENT_TYPE_ID_TO_NAME.items()}


ROOM_TYPE_ID_TO_NAME = {
    RoomType.STUDY.value: "учебная аудитория",
    RoomType.LECTURE.value: "лекционная аудитория",
    RoomType.MEETING.value: "переговорная",
    RoomType.CONFERENCE.value: "конференц-зал",
    RoomType.ASSEMBLY.value: "актовый зал",
}
ROOM_TYPE_NAME_TO_ID = {v: k for k, v in ROOM_TYPE_ID_TO_NAME.items()}


EQUIPMENT_TYPE_ID_TO_NAME = {
    EquipmentType.PROJECTOR.value: "проектор",
    EquipmentType.LAPTOP.value: "ноутбук",
    EquipmentType.MICROPHONE.value: "микрофон",
}
EQUIPMENT_TYPE_NAME_TO_ID = {v: k for k, v in EQUIPMENT_TYPE_ID_TO_NAME.items()}


EVENT_TYPE_ID_TO_NAME = {
    EventType.STUDY.value: "учебное занятие",
    EventType.CONSULTATION.value: "консультация",
    EventType.MEETING.value: "собрание",
    EventType.CONFERENCE.value: "конференция",
    EventType.PUBLIC.value: "общественное мероприятие",
}
EVENT_TYPE_NAME_TO_ID = {v: k for k, v in EVENT_TYPE_ID_TO_NAME.items()}


NOTIFICATION_ID_TO_NAME = {
    1: "продвижение в очереди",
    2: "создание мероприятия",
    3: "отмена мероприятия",
}
NOTIFICATION_NAME_TO_ID = {
    "queue_promoted": 1,
    "queue_progress": 1,
    "queue_joined": 1,
    "booking_confirmed": 1,
    "event_created": 2,
    "event_requirements_updated": 2,
    "event_rescheduled": 2,
    "event_cancelled": 3,
}

ACCESS_TYPE_ID_TO_NAME = {
    AccessType.BOOKING_ALLOWED.value: "booking_allowed",
    AccessType.VIEW_ONLY.value: "view_only",
}
ACCESS_TYPE_NAME_TO_ID = {v: k for k, v in ACCESS_TYPE_ID_TO_NAME.items()}


__all__ = [
    "UserRole",
    "DepartmentType",
    "RoomType",
    "EquipmentType",
    "EventType",
    "EventStatus",
    "BookingStatus",
    "AccessType",
    "ROLE_ID_TO_NAME",
    "ROLE_NAME_TO_ID",
    "DEPARTMENT_TYPE_ID_TO_NAME",
    "DEPARTMENT_TYPE_NAME_TO_ID",
    "ROOM_TYPE_ID_TO_NAME",
    "ROOM_TYPE_NAME_TO_ID",
    "EQUIPMENT_TYPE_ID_TO_NAME",
    "EQUIPMENT_TYPE_NAME_TO_ID",
    "EVENT_TYPE_ID_TO_NAME",
    "EVENT_TYPE_NAME_TO_ID",
    "NOTIFICATION_ID_TO_NAME",
    "NOTIFICATION_NAME_TO_ID",
    "ACCESS_TYPE_ID_TO_NAME",
    "ACCESS_TYPE_NAME_TO_ID",
]
