import pyodbc

from app.application.errors import ApplicationError, ConflictError, ForbiddenError, NotFoundError
from app.infrastructure.repositories.booking_repository_v2 import BookingRepository


class EventService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def list_events(self, *, organizer_id: int | None) -> list[dict]:
        return self._repository.list_events(organizer_id=organizer_id)

    def create_event(
        self,
        *,
        event_title: str,
        organizer_id: int,
        event_type: str,
        slots: list[dict],
    ) -> dict:
        equipment_catalog = {int(item["equipment_id"]): item for item in self._repository.list_equipment()}

        def normalize_requirements(raw_requirements: list[dict], *, context_label: str) -> list[dict]:
            normalized: list[dict] = []
            seen_equipment_ids: set[int] = set()
            for requirement in raw_requirements:
                equipment_id = int(requirement["equipment_id"])
                required_quantity = int(requirement["required_quantity"])
                if equipment_id in seen_equipment_ids:
                    raise ConflictError(f"{context_label} содержит повторения")
                seen_equipment_ids.add(equipment_id)

                equipment = equipment_catalog.get(equipment_id)
                if equipment is None:
                    raise ConflictError(f"Оборудования с таким id={equipment_id} не существует.")
                if not bool(equipment["eq_is_countable"]) and required_quantity != 1:
                    raise ConflictError(
                        f'Оборудование "{equipment["equipment_name"]}" неколичественное, выставите количество 1.'
                    )
                if required_quantity <= 0:
                    raise ConflictError(f"Нельзя взять 0 и меньше {equipment['equipment_name']}")

                normalized.append(
                    {
                        "equipment_id": equipment_id,
                        "required_quantity": required_quantity,
                    }
                )
            return normalized

        normalized_slots: list[dict] = []
        for slot_index, slot in enumerate(slots, start=1):
            slot_participant_count = slot.get("participant_count")
            if slot_participant_count is None:
                raise ConflictError(f"Введите кол-во участников в слоте #{slot_index}")
            slot_participant_count = int(slot_participant_count)
            if slot_participant_count <= 0:
                raise ConflictError(f"Количество участников для слота #{slot_index} должно быть больше 0.")
            slot_requirements = normalize_requirements(
                slot.get("equipment_requirements", []),
                context_label=f"Оборудование для слота #{slot_index}",
            )

            normalized_slots.append(
                {
                    "slot_start": slot["slot_start"],
                    "slot_finish": slot["slot_finish"],
                    "participant_count": slot_participant_count,
                    "equipment_requirements": slot_requirements,
                }
            )

        try:
            return self._repository.create_event_with_slots_and_requirements(
                event_title=event_title,
                organizer_id=organizer_id,
                event_type=event_type,
                slots=normalized_slots,
            )
        except ValueError as error:
            raise ApplicationError(str(error), status_code=400) from error
        except pyodbc.IntegrityError as error:
            message = str(error).lower()
            if "uq_events_title_organizer" in message:
                raise ConflictError("У вас уже есть мероприятие с таким названием.") from error
            if "fk_events_users" in message:
                raise ConflictError("Организатора не существует.") from error
            if "fk_booking_equipment_requirements_equipment" in message:
                raise ConflictError("Одно из выбранных устройств не существует.") from error
            if "uq_booking_equipment_requirements" in message:
                raise ConflictError("Требования к оборудованию для одного из интервалов содержат повторения.") from error
            if "chk_bookings_time" in message:
                raise ConflictError("Для каждого интервала время старта должно быть меньше времени окончания") from error
            if "chk_bookings_participant_count" in message:
                raise ConflictError("Участников должно быть более 0") from error
            raise ConflictError("Не получилось создать мероприятие") from error

    def get_event(self, event_id: int) -> dict:
        details = self._repository.get_event_details(event_id)
        if details is None:
            raise NotFoundError("Мероприятие не найдено")
        return details

    def update_event_requirements(
        self,
        *,
        event_id: int,
        requester_user_id: int,
        slots: list[dict],
    ) -> dict:
        equipment_catalog = {int(item["equipment_id"]): item for item in self._repository.list_equipment()}

        def normalize_requirements(raw_requirements: list[dict], *, context_label: str) -> list[dict]:
            normalized: list[dict] = []
            seen_equipment_ids: set[int] = set()
            for requirement in raw_requirements:
                equipment_id = int(requirement["equipment_id"])
                required_quantity = int(requirement["required_quantity"])
                if equipment_id in seen_equipment_ids:
                    raise ConflictError(f"{context_label} содержит повторения")
                seen_equipment_ids.add(equipment_id)

                equipment = equipment_catalog.get(equipment_id)
                if equipment is None:
                    raise ConflictError(f"Оборудование с id={equipment_id} не существует.")
                if not bool(equipment["eq_is_countable"]) and required_quantity != 1:
                    raise ConflictError(
                        f'Оборудование "{equipment["equipment_name"]}" неколичественное, вставьте 1.'
                    )
                if required_quantity <= 0:
                    raise ConflictError(f"Нельзя взять 0 {equipment['equipment_name']}")

                normalized.append(
                    {
                        "equipment_id": equipment_id,
                        "required_quantity": required_quantity,
                    }
                )
            return normalized

        seen_slot_ids: set[int] = set()
        normalized_slots: list[dict] = []
        for slot_index, slot in enumerate(slots, start=1):
            event_slot_id = int(slot["event_slot_id"])
            if event_slot_id in seen_slot_ids:
                raise ConflictError("Повторения в бронированиях")
            seen_slot_ids.add(event_slot_id)
            slot_participant_raw = slot.get("participant_count")
            if slot_participant_raw is None:
                raise ConflictError(f"Выставьте кол-во учатсников для интервала #{slot_index}")
            slot_participant_count = int(slot_participant_raw)
            if slot_participant_count <= 0:
                raise ConflictError(f"Количество участников для интервала #{slot_index} должно быть больше 0.")
            normalized_slots.append(
                {
                    "event_slot_id": event_slot_id,
                    "participant_count": slot_participant_count,
                    "equipment_requirements": normalize_requirements(
                        slot.get("equipment_requirements", []),
                        context_label=f"Требования к оборудованию для интервала #{slot_index}",
                    ),
                }
            )

        try:
            return self._repository.update_event_requirements_without_bookings(
                event_id=event_id,
                requester_user_id=requester_user_id,
                slots=normalized_slots,
            )
        except ValueError as error:
            message = str(error)
            if "active room bookings" in message.lower() or "has active booking status" in message.lower():
                raise ConflictError(message) from error
            raise ApplicationError(message, status_code=400) from error
        except PermissionError as error:
            raise ForbiddenError(str(error)) from error
        except pyodbc.IntegrityError as error:
            message = str(error).lower()
            if "fk_booking_equipment_requirements_equipment" in message:
                raise ConflictError("Одно из выбранных устройств не существует.") from error
            if "uq_booking_equipment_requirements" in message:
                raise ConflictError("Требования к оборудованию для одного из интервалов содержат повторения.") from error
            if "chk_booking_equipment_required_quantity" in message:
                raise ConflictError("Нельзя запросить 0 оборудования") from error
            if "chk_bookings_participant_count" in message:
                raise ConflictError("Количество участников для каждого интервала должно быть больше 0.") from error
            raise ConflictError("Requirements for the event cannot be updated due to DB constraints") from error

    def find_rooms(
        self,
        *,
        event_id: int,
        user_id: int,
        event_slot_id: int,
        desired_room_type: str | None,
    ) -> list[dict]:
        event = self._repository.get_event(event_id)
        if event is None:
            raise NotFoundError("Event not found")
        return self._repository.find_available_rooms(
            event_id=event_id,
            user_id=user_id,
            event_slot_id=event_slot_id,
            desired_room_type=desired_room_type,
        )

    def create_booking(
        self,
        *,
        event_id: int,
        event_slot_id: int,
        room_id: int,
        requester_user_id: int,
        allow_queue: bool,
        desired_room_type: str | None,
    ) -> dict:
        try:
            return self._repository.create_booking_or_queue(
                event_id=event_id,
                event_slot_id=event_slot_id,
                room_id=room_id,
                requester_user_id=requester_user_id,
                allow_queue=allow_queue,
                desired_room_type=desired_room_type,
            )
        except ValueError as error:
            raise ApplicationError(str(error), status_code=400) from error
        except PermissionError as error:
            raise ForbiddenError(str(error)) from error
        except pyodbc.IntegrityError as error:
            message = str(error).lower()
            raise ConflictError("Бронирование не может быть создано из-за ограничений БД") from error

    def cancel_event(self, *, event_id: int, cancelled_by_user_id: int, cancel_reason: str | None) -> dict:
        try:
            return self._repository.cancel_event(
                event_id=event_id,
                cancelled_by_user_id=cancelled_by_user_id,
                cancel_reason=cancel_reason,
            )
        except ValueError as error:
            raise NotFoundError(str(error)) from error
        except PermissionError as error:
            raise ForbiddenError(str(error)) from error

    def reschedule_event(
        self,
        *,
        event_id: int,
        requester_user_id: int,
        slots: list[dict],
        room_assignments: list[dict],
        default_allow_queue: bool,
    ) -> dict:
        try:
            return self._repository.reschedule_event(
                event_id=event_id,
                requester_user_id=requester_user_id,
                slots=slots,
                room_assignments=room_assignments,
                default_allow_queue=default_allow_queue,
            )
        except ValueError as error:
            raise ApplicationError(str(error), status_code=400) from error
        except PermissionError as error:
            raise ForbiddenError(str(error)) from error
        except pyodbc.IntegrityError as error:
            message = str(error).lower()
            if "chk_bookings_time" in message:
                raise ConflictError("Время окончания интервала должно быть позже времени начала.") from error
            raise ConflictError("Операция переноса нарушает ограничения БД") from error
