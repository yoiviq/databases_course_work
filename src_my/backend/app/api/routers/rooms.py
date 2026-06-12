from fastapi import APIRouter, Depends

from app.api.dependencies import get_room_service
from app.application.services.room_service import RoomService

router = APIRouter(tags=["rooms-equipment"])


@router.get("/rooms")
def list_rooms(service: RoomService = Depends(get_room_service)) -> list[dict]:
    return service.list_rooms()


@router.get("/equipment")
def list_equipment(service: RoomService = Depends(get_room_service)) -> list[dict]:
    return service.list_equipment()


@router.get("/rooms/{room_id}/access-rules")
def list_access_rules(room_id: int, service: RoomService = Depends(get_room_service)) -> list[dict]:
    return service.list_access_rules(room_id=room_id)
