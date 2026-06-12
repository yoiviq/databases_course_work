from fastapi import APIRouter, Depends

from app.api.dependencies import get_event_service
from app.api.schemas import (
    CancelEventRequest,
    CreateBookingRequest,
    EventCreateRequest,
    FindRoomsRequest,
    RescheduleEventRequest,
    UpdateEventRequirementsRequest,
)
from app.application.services.event_service import EventService

router = APIRouter(prefix="/events", tags=["events"])

@router.get("")
def list_events(organizer_id: int | None = None, service: EventService = Depends(get_event_service)) -> list[dict]:
    return service.list_events(organizer_id=organizer_id)


@router.post("")
def create_event(payload: EventCreateRequest, service: EventService = Depends(get_event_service)) -> dict:
    return service.create_event(
        event_title=payload.event_title,
        organizer_id=payload.organizer_id,
        event_type=payload.event_type,
        slots=[slot.model_dump() for slot in payload.slots],
    )


@router.get("/{event_id}")
def get_event(event_id: int, service: EventService = Depends(get_event_service)) -> dict:
    return service.get_event(event_id)


@router.post("/{event_id}/find-rooms")
def find_rooms(
    event_id: int,
    payload: FindRoomsRequest,
    service: EventService = Depends(get_event_service),
) -> list[dict]:
    return service.find_rooms(
        event_id=event_id,
        user_id=payload.user_id,
        event_slot_id=payload.event_slot_id,
        desired_room_type=payload.desired_room_type,
    )


@router.post("/{event_id}/bookings")
def create_booking(
    event_id: int,
    payload: CreateBookingRequest,
    service: EventService = Depends(get_event_service),
) -> dict:
    return service.create_booking(
        event_id=event_id,
        event_slot_id=payload.event_slot_id,
        room_id=payload.room_id,
        requester_user_id=payload.requester_user_id,
        allow_queue=payload.allow_queue,
        desired_room_type=payload.desired_room_type,
    )


@router.post("/{event_id}/cancel")
def cancel_event(
    event_id: int,
    payload: CancelEventRequest,
    service: EventService = Depends(get_event_service),
) -> dict:
    return service.cancel_event(
        event_id=event_id,
        cancelled_by_user_id=payload.cancelled_by_user_id,
        cancel_reason=payload.cancel_reason,
    )


@router.post("/{event_id}/reschedule")
def reschedule_event(
    event_id: int,
    payload: RescheduleEventRequest,
    service: EventService = Depends(get_event_service),
) -> dict:
    return service.reschedule_event(
        event_id=event_id,
        requester_user_id=payload.requester_user_id,
        slots=[slot.model_dump() for slot in payload.slots],
        room_assignments=[assignment.model_dump() for assignment in payload.room_assignments],
        default_allow_queue=payload.default_allow_queue,
    )


@router.post("/{event_id}/update-requirements")
def update_event_requirements(
    event_id: int,
    payload: UpdateEventRequirementsRequest,
    service: EventService = Depends(get_event_service),
) -> dict:
    return service.update_event_requirements(
        event_id=event_id,
        requester_user_id=payload.requester_user_id,
        slots=[slot.model_dump() for slot in payload.slots],
    )
