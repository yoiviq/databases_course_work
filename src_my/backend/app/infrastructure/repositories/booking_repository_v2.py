from __future__ import annotations

from datetime import datetime
from typing import Any

import pyodbc
import json

from app.domain import enums
from app.infrastructure.db.connection import SqlServerConnectionFactory
from app.infrastructure.repositories import booking_queries_v2_enums as q


class BookingRepository:
    def __init__(self, connection_factory: SqlServerConnectionFactory) -> None:
        self._connection_factory = connection_factory

    @staticmethod
    def _fetchone_dict(cursor: pyodbc.Cursor) -> dict[str, Any] | None:
        row = cursor.fetchone()
        if row is None:
            return None
        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row, strict=False))

    @staticmethod
    def _fetchall_dict(cursor: pyodbc.Cursor) -> list[dict[str, Any]]:
        rows = cursor.fetchall()
        if not rows:
            return []
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row, strict=False)) for row in rows]

    @staticmethod
    def _move_to_result_set(cursor: pyodbc.Cursor) -> bool:
        while cursor.description is None:
            if not cursor.nextset():
                return False
        return True

    @staticmethod
    def _insert_notification(
        cursor: pyodbc.Cursor,
        *,
        user_id: int,
        notification_type: Any,
        title: str,
        message_text: str,
    ) -> None:
        ntype = notification_type
        if isinstance(notification_type, str):
            ntype = enums.NOTIFICATION_NAME_TO_ID.get(notification_type, notification_type)
        cursor.execute(q.INSERT_NOTIFICATION, (user_id, ntype, title, message_text))

    # --- mapping helpers (DB numeric -> API-friendly strings) ---
    @staticmethod
    def _map_department_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("dept_type") is not None:
            try:
                row["dept_type"] = enums.DEPARTMENT_TYPE_ID_TO_NAME.get(int(row["dept_type"]), row["dept_type"])
            except Exception:
                pass
        return row

    @staticmethod
    def _map_user_department_role_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("role_id") is not None:
            try:
                row["role_in_dept"] = enums.ROLE_ID_TO_NAME.get(int(row["role_id"]), row["role_id"])
            except Exception:
                row["role_in_dept"] = row.get("role_id")
        if row.get("dept_type") is not None:
            try:
                row["dept_type"] = enums.DEPARTMENT_TYPE_ID_TO_NAME.get(int(row["dept_type"]), row["dept_type"]) 
            except Exception:
                pass
        return row

    @staticmethod
    def _map_room_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("room_type") is not None:
            try:
                row["room_type"] = enums.ROOM_TYPE_ID_TO_NAME.get(int(row["room_type"]), row["room_type"])
            except Exception:
                pass
        return row

    @staticmethod
    def _map_equipment_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("equipment_type") is not None:
            try:
                row["equipment_type"] = enums.EQUIPMENT_TYPE_ID_TO_NAME.get(int(row["equipment_type"]), row["equipment_type"])
            except Exception:
                pass
        return row

    @staticmethod
    def _map_event_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("event_type") is not None:
            try:
                row["event_type"] = enums.EVENT_TYPE_ID_TO_NAME.get(int(row["event_type"]), row["event_type"])
            except Exception:
                pass
        if row.get("event_status") is not None:
            try:
                row["event_status"] = enums.EventStatus(int(row["event_status"]) ).name.lower()
            except Exception:
                # keep as-is
                pass
        return row

    @staticmethod
    def _map_booking_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("booking_status") is not None:
            try:
                row["booking_status"] = enums.BookingStatus(int(row["booking_status"]) ).name.lower()
            except Exception:
                pass
        return row

    @staticmethod
    def _map_notification_row(row: dict[str, Any]) -> dict[str, Any]:
        if not row:
            return row
        if row.get("notification_type") is not None:
            try:
                val = int(row["notification_type"]) if row["notification_type"] is not None else None
                row["notification_type"] = enums.NOTIFICATION_ID_TO_NAME.get(val, row["notification_type"]) 
            except Exception:
                pass
        return row

    # --- CRUD and listing methods ---
    def get_user_by_login(self, user_login: str) -> dict[str, Any] | None:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_USER_BY_LOGIN, (user_login,))
            return self._fetchone_dict(cursor)

    def list_users(self) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_USERS)
            return self._fetchall_dict(cursor)

    def create_user(self, *, user_login: str, user_fullname: str, user_email: str, user_phone: str) -> dict[str, Any]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.INSERT_USER, (user_login, user_fullname, user_email, user_phone))
            created = self._fetchone_dict(cursor)
            connection.commit()
            if created is None:
                raise RuntimeError("Failed to create user")
            return created

    def create_user_department_role(self, *, user_id: int, dept_id: int, role_in_dept: Any) -> dict[str, Any]:
        # role_in_dept: either numeric id or friendly name
        role_param = role_in_dept
        if isinstance(role_in_dept, str):
            role_param = enums.ROLE_NAME_TO_ID.get(role_in_dept, role_in_dept)
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.INSERT_USER_DEPARTMENT_ROLE, (user_id, dept_id, role_param))
            created = self._fetchone_dict(cursor) if self._move_to_result_set(cursor) else None
            connection.commit()
            if created is None:
                raise RuntimeError("Failed to create user department role")
            # add mapped role name for API
            try:
                created["role_in_dept"] = enums.ROLE_ID_TO_NAME.get(int(created.get("role_id")), created.get("role_id"))
            except Exception:
                pass
            return created

    def list_user_department_roles(self, *, user_id: int) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_USER_DEPARTMENT_ROLES_BY_USER, (user_id,))
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_user_department_role_row(r)
            return rows

    def delete_user_department_role(self, *, user_id: int, user_dept_role_id: int) -> bool:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_ROLE_BY_USER_DEPT_ROLE_ID, (user_dept_role_id, user_id))
            role_row = cursor.fetchone()
            if role_row is None:
                connection.rollback()
                return False
            try:
                role_id = int(role_row[0])
            except Exception:
                connection.rollback()
                raise
            if role_id == enums.UserRole.ADMIN.value:
                cursor.execute(q.COUNT_DISTINCT_ADMIN_USERS)
                admins_row = cursor.fetchone()
                admin_users_count = int(admins_row[0]) if admins_row is not None else 0
                if admin_users_count <= 1:
                    connection.rollback()
                    raise ValueError("Cannot remove last admin role")

            cursor.execute(q.DELETE_USER_DEPARTMENT_ROLE_BY_ID_AND_USER, (user_dept_role_id, user_id))
            deleted = cursor.rowcount > 0
            if deleted:
                connection.commit()
            else:
                connection.rollback()
            return deleted

    def list_departments(self) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_DEPARTMENTS)
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_department_row(r)
            return rows

    def list_rooms(self) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_ROOMS_WITH_DEPARTMENT)
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_room_row(r)
            return rows

    def get_room_by_id(self, room_id: int) -> dict[str, Any] | None:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_ROOM_BY_ID, (room_id,))
            row = self._fetchone_dict(cursor)
            return self._map_room_row(row) if row is not None else None

    def list_equipment(self) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_EQUIPMENT)
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_equipment_row(r)
            return rows

    def list_room_access_rules(self, *, room_id: int) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_ROOM_ACCESS_RULES_BY_ROOM, (room_id,))
            rows = self._fetchall_dict(cursor)
            for r in rows:
                # map role and dept type and access type
                try:
                    r["role_in_dept"] = enums.ROLE_ID_TO_NAME.get(int(r.get("role_id")), r.get("role_id"))
                except Exception:
                    pass
                try:
                    r["dept_type"] = enums.DEPARTMENT_TYPE_ID_TO_NAME.get(int(r.get("dept_type")), r.get("dept_type"))
                except Exception:
                    pass
                try:
                    r["access_type"] = enums.ACCESS_TYPE_ID_TO_NAME.get(int(r.get("access_type")), r.get("access_type"))
                except Exception:
                    pass
            
            print(json.dumps(rows, indent=4, ensure_ascii=False))

            return rows

    def get_event(self, event_id: int) -> dict[str, Any] | None:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_EVENT_BY_ID, (event_id,))
            event = self._fetchone_dict(cursor)
            if event is None:
                return None
            self._map_event_row(event)
            return event

    def get_event_details(self, event_id: int) -> dict[str, Any] | None:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_EVENT_BY_ID, (event_id,))
            event = self._fetchone_dict(cursor)
            if event is None:
                return None
            self._map_event_row(event)

            cursor.execute(q.SELECT_EVENT_SLOTS_BY_EVENT, (event_id,))
            slots = self._fetchall_dict(cursor)
            for s in slots:
                self._map_booking_row(s)

            cursor.execute(q.SELECT_EVENT_SLOT_REQUIREMENTS_BY_EVENT, (event_id,))
            slot_requirements = self._fetchall_dict(cursor)

            cursor.execute(q.SELECT_EVENT_BOOKINGS, (event_id,))
            bookings = self._fetchall_dict(cursor)
            for b in bookings:
                self._map_booking_row(b)

            return {
                "event": event,
                "slots": slots,
                "requirements": [],
                "slot_requirements": slot_requirements,
                "bookings": bookings,
            }

    def list_events(self, *, organizer_id: int | None) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.UPDATE_EXPIRED_EVENTS_TO_COMPLETED)
            connection.commit()
            cursor.execute(q.SELECT_EVENTS, (organizer_id, organizer_id))
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_event_row(r)
            return rows

    def create_event_with_slots_and_requirements(
        self,
        *,
        event_title: str,
        organizer_id: int,
        event_type: Any,
        slots: list[dict[str, Any]],
    ) -> dict[str, Any]:
        # allow either numeric event_type id or friendly name
        etype_param = event_type
        if isinstance(event_type, str):
            etype_param = enums.EVENT_TYPE_NAME_TO_ID.get(event_type, event_type)

        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            try:
                normalized_slots: list[tuple[datetime, datetime]] = []
                for slot in slots:
                    slot_start = slot["slot_start"]
                    slot_finish = slot["slot_finish"]
                    if slot_finish <= slot_start:
                        raise ValueError("Each slot must have finish time later than start time")
                    normalized_slots.append((slot_start, slot_finish))

                normalized_slots.sort(key=lambda item: item[0])
                for index in range(1, len(normalized_slots)):
                    if normalized_slots[index][0] < normalized_slots[index - 1][1]:
                        raise ValueError("Event intervals cannot overlap each other")

                cursor.execute(q.INSERT_EVENT, (event_title, organizer_id, etype_param, enums.EventStatus.CREATED.value))
                event = self._fetchone_dict(cursor)
                if event is None:
                    raise RuntimeError("Failed to create event")

                for slot in slots:
                    cursor.execute(
                        q.INSERT_EVENT_SLOT_RETURN_ID,
                        (
                            event["event_id"],
                            slot["slot_start"],
                            slot["slot_finish"],
                            int(slot["participant_count"]),
                        ),
                    )
                    slot_row = cursor.fetchone()
                    if slot_row is None:
                        raise RuntimeError("Failed to create event slot")

                    created_slot_id = int(slot_row[0])
                    for requirement in slot.get("equipment_requirements", []):
                        cursor.execute(q.INSERT_EVENT_SLOT_EQUIPMENT_REQUIREMENT, (created_slot_id, requirement["equipment_id"], requirement["required_quantity"]))

                self._insert_notification(
                    cursor,
                    user_id=organizer_id,
                    notification_type="event_created",
                    title="Мероприятие создано",
                    message_text=f'Мероприятие "{event_title}" создано и ожидает подбора аудитории.',
                )
                connection.commit()

                # map event status/type for API
                self._map_event_row(event)
                return event
            except Exception:
                connection.rollback()
                raise

    def update_event_requirements_without_bookings(
        self,
        *,
        event_id: int,
        requester_user_id: int,
        slots: list[dict[str, Any]],
    ) -> dict[str, Any]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(q.SET_SERIALIZABLE)

                cursor.execute(q.SELECT_EVENT_FOR_UPDATE, (event_id,))
                event = self._fetchone_dict(cursor)
                if event is None:
                    raise ValueError("Event not found")
                if requester_user_id != int(event["organizer_id"]):
                    raise PermissionError("Only event organizer can update requirements")

                cursor.execute(q.SELECT_EVENT_BOOKINGS, (event_id,))
                event_bookings = self._fetchall_dict(cursor)
                booking_status_by_slot_id: dict[int, int] = {int(item["event_slot_id"]): int(item["booking_status"]) for item in event_bookings}
                if not booking_status_by_slot_id:
                    raise ValueError("Event has no slots")

                seen_slot_ids: set[int] = set()
                for slot in slots:
                    event_slot_id = int(slot["event_slot_id"])
                    if event_slot_id in seen_slot_ids:
                        raise ValueError("Slots list contains duplicates")
                    seen_slot_ids.add(event_slot_id)
                    slot_status = booking_status_by_slot_id.get(event_slot_id)
                    if slot_status is None:
                        raise ValueError(f"Event slot {event_slot_id} not found for event")
                    if slot_status in {enums.BookingStatus.CONFIRMED.value, enums.BookingStatus.QUEUED.value}:
                        raise ValueError(
                            f"Cannot update requirements for slot {event_slot_id} while it has active booking status '{slot_status}'."
                        )

                for slot in slots:
                    event_slot_id = int(slot["event_slot_id"])
                    participant_count = int(slot["participant_count"])
                    cursor.execute(q.UPDATE_EVENT_PARTICIPANT_COUNT, (participant_count, event_slot_id, event_id))
                    if cursor.rowcount == 0:
                        raise ValueError(f"Event slot {event_slot_id} not found for event")

                    cursor.execute(q.DELETE_EVENT_SLOT_EQUIPMENT_REQUIREMENTS_BY_SLOT, (event_slot_id,))
                    for requirement in slot.get("equipment_requirements", []):
                        cursor.execute(q.INSERT_EVENT_SLOT_EQUIPMENT_REQUIREMENT, (event_slot_id, requirement["equipment_id"], requirement["required_quantity"]))

                self._insert_notification(
                    cursor,
                    user_id=int(event["organizer_id"]),
                    notification_type="event_requirements_updated",
                    title="Требования мероприятия обновлены",
                    message_text=f'По мероприятию "{event["event_title"]}" обновлены требования и количество участников.',
                )

                connection.commit()
                return {"event_id": event_id, "updated_slots": len(slots)}
            except Exception:
                connection.rollback()
                raise

    def find_available_rooms(self,
                              *,
                              event_id: int,
                              user_id: int,
                              event_slot_id: int,
                              desired_room_type: Any,
                              ) -> list[dict[str, Any]]:
        drt = desired_room_type
        if isinstance(desired_room_type, str):
            drt = enums.ROOM_TYPE_NAME_TO_ID.get(desired_room_type, desired_room_type)
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_AVAILABLE_ROOMS, (event_id, event_slot_id, drt, drt, user_id, user_id))
            rooms = self._fetchall_dict(cursor)
            for room in rooms:
                room["is_busy"] = bool(room.get("is_busy"))
                self._map_room_row(room)
            return rooms

    @staticmethod
    def _slot_exists_for_event(cursor: pyodbc.Cursor, *, event_id: int, event_slot_id: int) -> bool:
        cursor.execute(q.SELECT_SLOT_EXISTS_FOR_EVENT, (event_slot_id, event_id))
        return cursor.fetchone() is not None

    @staticmethod
    def _room_has_booking_access(cursor: pyodbc.Cursor, *, room_id: int, user_id: int) -> bool:
        cursor.execute(q.SELECT_CAN_BOOK_ROOM, (user_id, room_id, room_id, user_id, room_id))
        row = cursor.fetchone()
        return bool(row and row[0] == 1)

    def _room_fits_event_slot(self, cursor: pyodbc.Cursor, *, room_id: int, event_id: int, event_slot_id: int, desired_room_type: Any) -> bool:
        drt = desired_room_type
        if isinstance(desired_room_type, str):
            drt = enums.ROOM_TYPE_NAME_TO_ID.get(desired_room_type, desired_room_type)
        cursor.execute(q.SELECT_ROOM_FITS_EVENT_SLOT, (event_id, event_slot_id, room_id, drt, drt))
        return cursor.fetchone() is not None

    @staticmethod
    def _room_has_time_conflict(cursor: pyodbc.Cursor, *, room_id: int, event_slot_id: int) -> bool:
        cursor.execute(q.SELECT_ROOM_TIME_CONFLICT, (event_slot_id, room_id))
        row = cursor.fetchone()
        return bool(row and row[0] == 1)

    def _refresh_event_status(self, cursor: pyodbc.Cursor, event_id: int) -> str:
        cursor.execute(q.COUNT_CONFIRMED_BOOKINGS_FOR_EVENT, (event_id,))
        confirmed_count = int(cursor.fetchone()[0])
        new_status_num = enums.EventStatus.ACTIVE.value if confirmed_count > 0 else enums.EventStatus.WAITING_BOOKING.value
        cursor.execute(q.UPDATE_EVENT_STATUS, (new_status_num, event_id))
        return enums.EventStatus(new_status_num).name.lower()

    def _advance_queue_for_cancelled_event(self, cursor: pyodbc.Cursor, *, cancelled_event_title: str, affected_queue: list[dict[str, Any]]) -> set[int]:
        if not affected_queue:
            return set()
        promoted_event_ids: set[int] = set()
        for queue_item in affected_queue:
            queued_booking_id = int(queue_item["booking_id"])
            queued_event_id = int(queue_item["event_id"])
            queued_event_slot_id = int(queue_item["event_slot_id"])
            queued_room_id = int(queue_item["room_id"])
            queued_event_title = str(queue_item["event_title"])
            queued_event_organizer_id = int(queue_item["organizer_id"])
            room_display = f'{queue_item.get("room_building")}, ауд. {queue_item.get("room_number")}'

            can_promote_now = not self._room_has_time_conflict(cursor, room_id=queued_room_id, event_slot_id=queued_event_slot_id)
            promoted = False
            if can_promote_now:
                cursor.execute(q.UPDATE_BOOKING_TO_CONFIRMED_IF_QUEUED, (queued_booking_id,))
                promoted = cursor.rowcount > 0

            if promoted:
                promoted_event_ids.add(queued_event_id)
                self._insert_notification(cursor, user_id=queued_event_organizer_id, notification_type="queue_promoted", title="Очередь продвинулась: бронь подтверждена", message_text=(f'После отмены мероприятия "{cancelled_event_title}" в аудитории {room_display} ' f'ваша заявка по мероприятию "{queued_event_title}" подтверждена.'))
            else:
                self._insert_notification(cursor, user_id=queued_event_organizer_id, notification_type="queue_progress", title="Очередь продвинулась", message_text=(f'После отмены мероприятия "{cancelled_event_title}" в аудитории {room_display} ' f'ваша заявка по мероприятию "{queued_event_title}" остаётся в очереди.'))
        return promoted_event_ids

    def create_booking_or_queue(self, *, event_id: int, event_slot_id: int, room_id: int, requester_user_id: int, allow_queue: bool, desired_room_type: Any) -> dict[str, Any]:
        drt = desired_room_type
        if isinstance(desired_room_type, str):
            drt = enums.ROOM_TYPE_NAME_TO_ID.get(desired_room_type, desired_room_type)
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(q.SET_SERIALIZABLE)

                if not self._slot_exists_for_event(cursor, event_id=event_id, event_slot_id=event_slot_id):
                    raise ValueError("Slot does not belong to event")

                cursor.execute(q.SELECT_EVENT_ORGANIZER_AND_TITLE, (event_id,))
                event_row = cursor.fetchone()
                if event_row is None:
                    raise ValueError("Event not found")
                organizer_id = int(event_row[0])
                event_title = str(event_row[1])
                if requester_user_id != organizer_id:
                    raise PermissionError("Only event organizer can create bookings for this event")

                if not self._room_fits_event_slot(cursor, room_id=room_id, event_id=event_id, event_slot_id=event_slot_id, desired_room_type=drt):
                    raise ValueError("Room does not satisfy event requirements")

                if not self._room_has_booking_access(cursor, room_id=room_id, user_id=requester_user_id):
                    raise PermissionError("User does not have booking access to this room")

                has_conflict = self._room_has_time_conflict(cursor, room_id=room_id, event_slot_id=event_slot_id)
                booking_status_num = enums.BookingStatus.CONFIRMED.value
                if has_conflict:
                    if not allow_queue:
                        raise ValueError("Selected room is already occupied during the requested slot")
                    booking_status_num = enums.BookingStatus.QUEUED.value

                cursor.execute(q.INSERT_BOOKING_RETURN_FULL, (room_id, booking_status_num, event_slot_id))
                booking = self._fetchone_dict(cursor)
                if booking is None:
                    raise RuntimeError("Failed to create booking")

                if booking_status_num == enums.BookingStatus.CONFIRMED.value:
                    title = "Бронирование подтверждено"
                    notification_type = "booking_confirmed"
                    message_text = f'Бронирование по мероприятию "{event_title}" подтверждено.'
                    booking["queue_size_for_slot"] = 0
                else:
                    title = "Заявка поставлена в очередь"
                    notification_type = "queue_joined"
                    message_text = f'Для мероприятия "{event_title}" создана заявка в очередь.'
                    cursor.execute(q.COUNT_QUEUED_BOOKINGS_OVERLAP_FOR_ROOM_AND_SLOT, (event_slot_id, room_id))
                    queue_size_row = cursor.fetchone()
                    booking["queue_size_for_slot"] = int(queue_size_row[0]) if queue_size_row is not None else 1

                # notify and map returned booking status to API-friendly string
                self._insert_notification(cursor, user_id=organizer_id, notification_type=notification_type, title=title, message_text=message_text)
                self._refresh_event_status(cursor, event_id)
                connection.commit()

                self._map_booking_row(booking)
                return booking
            except Exception:
                connection.rollback()
                raise

    def cancel_event(self, *, event_id: int, cancelled_by_user_id: int, cancel_reason: str | None) -> dict[str, Any]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(q.SET_SERIALIZABLE)
                cursor.execute(q.SELECT_EVENT_FOR_UPDATE, (event_id,))
                event = self._fetchone_dict(cursor)
                if event is None:
                    raise ValueError("Event not found")
                if cancelled_by_user_id != int(event.get("organizer_id")):
                    raise PermissionError("Only event organizer can cancel this event")

                cursor.execute(q.SELECT_QUEUED_BOOKINGS_AFFECTED_BY_EVENT_CANCELLATION, (event_id, event_id))
                affected_queue = self._fetchall_dict(cursor)

                cursor.execute(q.UPDATE_EVENT_STATUS, (enums.EventStatus.CANCELLED.value, event_id))
                cursor.execute(q.CANCEL_EVENT_BOOKINGS, (enums.BookingStatus.CANCELLED.value, cancel_reason, event_id))

                promoted_event_ids = self._advance_queue_for_cancelled_event(cursor, cancelled_event_title=str(event.get("event_title")), affected_queue=affected_queue)
                for promoted_event_id in promoted_event_ids:
                    self._refresh_event_status(cursor, promoted_event_id)

                self._insert_notification(cursor, user_id=int(event.get("organizer_id")), notification_type="event_cancelled", title="Мероприятие отменено", message_text=f'Мероприятие "{event.get("event_title")}" отменено. Связанные бронирования отменены.')
                if cancelled_by_user_id != int(event.get("organizer_id")):
                    self._insert_notification(cursor, user_id=cancelled_by_user_id, notification_type="event_cancelled", title="Отмена выполнена", message_text=f'Вы отменили мероприятие "{event.get("event_title")}".')

                connection.commit()
                return {"event_id": event_id, "event_status": enums.EventStatus.CANCELLED.name.lower()}
            except Exception:
                connection.rollback()
                raise

    def reschedule_event(self, *, event_id: int, requester_user_id: int, slots: list[dict[str, Any]], room_assignments: list[dict[str, Any]], default_allow_queue: bool) -> dict[str, Any]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(q.SET_SERIALIZABLE)
                cursor.execute(q.SELECT_EVENT_FOR_UPDATE, (event_id,))
                event = self._fetchone_dict(cursor)
                if event is None:
                    raise ValueError("Event not found")
                if requester_user_id != int(event.get("organizer_id")):
                    raise PermissionError("Only event organizer can reschedule this event")

                cursor.execute(q.SELECT_EVENT_SLOTS_BY_EVENT, (event_id,))
                current_slots = self._fetchall_dict(cursor)
                if not current_slots:
                    raise ValueError("Event has no slots to reschedule")

                slot_windows: dict[int, tuple[datetime, datetime]] = {int(slot_row["event_slot_id"]): (slot_row["slot_start"], slot_row["slot_finish"]) for slot_row in current_slots}
                seen_slot_ids: set[int] = set()
                for slot in slots:
                    event_slot_id = int(slot["event_slot_id"])
                    if event_slot_id in seen_slot_ids:
                        raise ValueError("Slots list contains duplicates")
                    seen_slot_ids.add(event_slot_id)
                    if event_slot_id not in slot_windows:
                        raise ValueError(f"Event slot {event_slot_id} not found for event")

                    slot_start = slot["slot_start"]
                    slot_finish = slot["slot_finish"]
                    if slot_finish <= slot_start:
                        raise ValueError("Each slot must have finish time later than start time")

                    slot_windows[event_slot_id] = (slot_start, slot_finish)

                sorted_windows = sorted(slot_windows.values(), key=lambda item: item[0])
                for index in range(1, len(sorted_windows)):
                    if sorted_windows[index][0] < sorted_windows[index - 1][1]:
                        raise ValueError("Event intervals cannot overlap each other")

                for slot in slots:
                    cursor.execute(q.UPDATE_EVENT_SLOT_TIME, (slot["slot_start"], slot["slot_finish"], slot["event_slot_id"], event_id))
                    if cursor.rowcount == 0:
                        raise ValueError(f"Event slot {slot['event_slot_id']} not found for event")

                cursor.execute(q.CANCEL_BOOKINGS_DUE_TO_RESCHEDULE, (event_id,))

                created_booking_ids: list[int] = []
                for assignment in room_assignments:
                    event_slot_id = int(assignment["event_slot_id"])
                    if not self._slot_exists_for_event(cursor, event_id=event_id, event_slot_id=event_slot_id):
                        raise ValueError(f"Event slot {event_slot_id} not found for event")

                    if not self._room_fits_event_slot(cursor, room_id=assignment["room_id"], event_id=event_id, event_slot_id=event_slot_id, desired_room_type=assignment.get("desired_room_type")):
                        raise ValueError(f"Room {assignment['room_id']} does not satisfy event requirements")

                    if not self._room_has_booking_access(cursor, room_id=assignment["room_id"], user_id=requester_user_id):
                        raise PermissionError(f"No booking access for room {assignment['room_id']}")

                    has_conflict = self._room_has_time_conflict(cursor, room_id=assignment["room_id"], event_slot_id=event_slot_id)
                    booking_status_num = enums.BookingStatus.CONFIRMED.value
                    if has_conflict:
                        booking_status_num = enums.BookingStatus.QUEUED.value

                    cursor.execute(q.UPDATE_EVENT_SLOT_ASSIGNMENT_RETURN_ID, (assignment["room_id"], booking_status_num, event_slot_id, event_id))
                    if not self._move_to_result_set(cursor):
                        raise RuntimeError("Failed to read booking id after upsert")
                    booking_row = cursor.fetchone()
                    if booking_row is not None:
                        created_booking_ids.append(int(booking_row[0]))

                new_status = self._refresh_event_status(cursor, event_id)
                self._insert_notification(cursor, user_id=int(event.get("organizer_id")), notification_type="event_rescheduled", title="Мероприятие перенесено", message_text=f'Мероприятие "{event.get("event_title")}" было перенесено. Статус: {new_status}.')
                connection.commit()
                return {"event_id": event_id, "event_status": new_status, "new_booking_ids": created_booking_ids}
            except Exception:
                connection.rollback()
                raise

    def list_notifications(self, user_id: int) -> list[dict[str, Any]]:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.SELECT_NOTIFICATIONS_BY_USER, (user_id,))
            rows = self._fetchall_dict(cursor)
            for r in rows:
                self._map_notification_row(r)
            return rows

    def delete_notification(self, *, notification_id: int, user_id: int) -> bool:
        with self._connection_factory.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(q.DELETE_NOTIFICATION_BY_ID_AND_USER, (notification_id, user_id))
            deleted = cursor.rowcount > 0
            if deleted:
                connection.commit()
            else:
                connection.rollback()
            return deleted
