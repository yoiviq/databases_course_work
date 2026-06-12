from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

RoleName = Literal["студент", "преподаватель", "сотрудник", "администратор"]
EventTypeName = Literal["учебное занятие", "консультация", "собрание", "конференция", "общественное мероприятие"]


class AuthLoginRequest(BaseModel):
    user_login: str = Field(min_length=1, max_length=30)


class UserCreateRequest(BaseModel):
    user_login: str = Field(min_length=1, max_length=30)
    user_fullname: str = Field(min_length=1, max_length=90)
    user_email: EmailStr
    user_phone: str = Field(min_length=5, max_length=12)


class UserDepartmentRoleCreateRequest(BaseModel):
    dept_id: int = Field(gt=0)
    role_in_dept: RoleName


class BookingEquipmentRequirementInput(BaseModel):
    equipment_id: int = Field(gt=0)
    required_quantity: int = Field(gt=0)


class BookingIntervalInput(BaseModel):
    slot_start: datetime
    slot_finish: datetime
    participant_count: int = Field(gt=0)
    equipment_requirements: list[BookingEquipmentRequirementInput] = Field(default_factory=list)


class EventCreateRequest(BaseModel):
    event_title: str = Field(min_length=1, max_length=200)
    organizer_id: int = Field(gt=0)
    event_type: EventTypeName
    slots: list[BookingIntervalInput] = Field(min_length=1)


class FindRoomsRequest(BaseModel):
    user_id: int = Field(gt=0)
    event_slot_id: int = Field(gt=0)
    desired_room_type: str | None = Field(default=None, max_length=50)


class CreateBookingRequest(BaseModel):
    event_slot_id: int = Field(gt=0)
    room_id: int = Field(gt=0)
    requester_user_id: int = Field(gt=0)
    allow_queue: bool = True
    desired_room_type: str | None = Field(default=None, max_length=50)


class CancelEventRequest(BaseModel):
    cancelled_by_user_id: int = Field(gt=0)
    cancel_reason: str | None = None


class RescheduleSlotInput(BaseModel):
    event_slot_id: int = Field(gt=0)
    slot_start: datetime
    slot_finish: datetime


class RescheduleRoomAssignmentInput(BaseModel):
    event_slot_id: int = Field(gt=0)
    room_id: int = Field(gt=0)
    allow_queue: bool | None = None
    desired_room_type: str | None = Field(default=None, max_length=50)


class RescheduleEventRequest(BaseModel):
    requester_user_id: int = Field(gt=0)
    slots: list[RescheduleSlotInput] = Field(min_length=1)
    room_assignments: list[RescheduleRoomAssignmentInput] = Field(default_factory=list)
    default_allow_queue: bool = True


class UpdateEventRequirementsSlotInput(BaseModel):
    event_slot_id: int = Field(gt=0)
    participant_count: int = Field(gt=0)
    equipment_requirements: list[BookingEquipmentRequirementInput] = Field(default_factory=list)


class UpdateEventRequirementsRequest(BaseModel):
    requester_user_id: int = Field(gt=0)
    slots: list[UpdateEventRequirementsSlotInput] = Field(min_length=1)
