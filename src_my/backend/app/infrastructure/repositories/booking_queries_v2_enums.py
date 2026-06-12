INSERT_NOTIFICATION = """
INSERT INTO booking.notifications (user_id, notification_type, title, message_text, is_read)
VALUES (?, ?, ?, ?, 0);
"""

SELECT_USER_BY_LOGIN = """
SELECT user_id, user_login, user_fullname, user_email, user_phone
FROM booking.users
WHERE user_login = ?;
"""

SELECT_USERS = """
SELECT user_id, user_login, user_fullname, user_email, user_phone
FROM booking.users
ORDER BY user_fullname, user_id;
"""

INSERT_USER = """
INSERT INTO booking.users (user_login, user_fullname, user_email, user_phone)
OUTPUT INSERTED.user_id, INSERTED.user_login, INSERTED.user_fullname, INSERTED.user_email, INSERTED.user_phone
VALUES (?, ?, ?, ?);
"""

INSERT_USER_DEPARTMENT_ROLE = """
INSERT INTO booking.user_department_roles (user_id, dept_id, role_id)
OUTPUT INSERTED.user_dept_role_id, INSERTED.user_id, INSERTED.dept_id, INSERTED.role_id
VALUES (?, ?, ?);
"""

SELECT_DEPARTMENTS = """
SELECT d.dept_id,
       d.dept_name,
       d.dept_type
FROM booking.departments d
ORDER BY dept_name;
"""

SELECT_USER_DEPARTMENT_ROLES_BY_USER = """
SELECT udr.user_dept_role_id,
       udr.user_id,
       udr.dept_id,
       d.dept_name,
       d.dept_type,
       udr.role_id
FROM booking.user_department_roles udr
JOIN booking.departments d ON d.dept_id = udr.dept_id
WHERE udr.user_id = ?
ORDER BY d.dept_name, udr.role_id;
"""

DELETE_USER_DEPARTMENT_ROLE_BY_ID_AND_USER = """
DELETE FROM booking.user_department_roles
WHERE user_dept_role_id = ?
  AND user_id = ?;
"""

SELECT_ROLE_BY_USER_DEPT_ROLE_ID = """
SELECT udr.role_id
FROM booking.user_department_roles udr
WHERE udr.user_dept_role_id = ?
  AND udr.user_id = ?;
"""

COUNT_DISTINCT_ADMIN_USERS = """
SELECT COUNT(DISTINCT udr.user_id)
FROM booking.user_department_roles udr
WHERE udr.role_id = 4;
"""

SELECT_ROOMS_WITH_DEPARTMENT = """
SELECT r.room_id,
       r.room_building,
       r.room_number,
       r.room_floor,
       r.room_capacity,
       r.room_type,
       r.dept_id,
       d.dept_name
FROM booking.rooms r
LEFT JOIN booking.departments d ON d.dept_id = r.dept_id
ORDER BY r.room_building, r.room_number;
"""

SELECT_ROOM_BY_ID = """
SELECT r.room_id,
       r.room_building,
       r.room_number,
       r.room_floor,
       r.room_capacity,
       r.room_type,
       r.dept_id,
       d.dept_name
FROM booking.rooms r
LEFT JOIN booking.departments d ON d.dept_id = r.dept_id
WHERE r.room_id = ?;
"""

SELECT_EQUIPMENT = """
SELECT equipment_id, equipment_name, equipment_type, eq_software, eq_technical_spec, eq_is_countable
FROM booking.equipment
ORDER BY equipment_name;
"""

SELECT_ROOM_ACCESS_RULES_BY_ROOM = """
SELECT rar.access_rule_id,
       rar.room_id,
       rar.dept_id,
       d.dept_name,
       d.dept_type,
       rar.role_id,
       rar.access_type
FROM booking.room_access_rules rar
JOIN booking.departments d ON d.dept_id = rar.dept_id
WHERE rar.room_id = ?
ORDER BY d.dept_name, rar.role_id;
"""

SELECT_EVENT_BY_ID = """
SELECT e.event_id,
       e.event_title,
       e.organizer_id,
       COALESCE(MAX(b.participant_count), 0) AS participant_count,
       e.event_type,
       e.event_status
FROM booking.events e
LEFT JOIN booking.bookings b ON b.event_id = e.event_id
WHERE e.event_id = ?
GROUP BY e.event_id, e.event_title, e.organizer_id, e.event_type, e.event_status;
"""

SELECT_EVENTS = """
SELECT e.event_id,
       e.event_title,
       e.organizer_id,
       u.user_login AS organizer_login,
       u.user_fullname AS organizer_fullname,
       COALESCE(MAX(b.participant_count), 0) AS participant_count,
       e.event_type,
       e.event_status,
       MIN(b.booking_start) AS first_slot_start,
       MAX(b.booking_finish) AS last_slot_finish,
       SUM(CASE WHEN b.booking_status = 2 THEN 1 ELSE 0 END) AS confirmed_bookings,
       SUM(CASE WHEN b.booking_status = 3 THEN 1 ELSE 0 END) AS queued_bookings
FROM booking.events e
JOIN booking.users u ON u.user_id = e.organizer_id
LEFT JOIN booking.bookings b ON b.event_id = e.event_id
WHERE (? IS NULL OR e.organizer_id = ?)
GROUP BY e.event_id,
         e.event_title,
         e.organizer_id,
         u.user_login,
         u.user_fullname,
         e.event_type,
         e.event_status
ORDER BY e.event_id DESC;
"""

UPDATE_EXPIRED_EVENTS_TO_COMPLETED = """
;WITH event_last_slot AS (
    SELECT b.event_id, MAX(b.booking_finish) AS last_slot_finish
    FROM booking.bookings b
    WHERE b.booking_status IN (1, 2, 3, 5, 6)
    GROUP BY b.event_id
)
UPDATE e
SET e.event_status = 4
FROM booking.events e
JOIN event_last_slot els ON els.event_id = e.event_id
WHERE e.event_status IN (1, 2, 5)
  AND els.last_slot_finish <= SYSDATETIME();
"""

SELECT_EVENT_SLOTS_BY_EVENT = """
SELECT b.booking_id AS event_slot_id,
       b.event_id,
       b.booking_start AS slot_start,
       b.booking_finish AS slot_finish,
       b.participant_count
FROM booking.bookings b
WHERE event_id = ?
  AND b.booking_status IN (1, 2, 3)
ORDER BY b.booking_start, b.booking_id;
"""

SELECT_EVENT_SLOT_REQUIREMENTS_BY_EVENT = """
SELECT ber.booking_equipment_requirement_id AS event_slot_equipment_requirement_id,
       ber.booking_id AS event_slot_id,
       ber.equipment_id,
       ber.required_quantity
FROM booking.booking_equipment_requirements ber
JOIN booking.bookings b ON b.booking_id = ber.booking_id
WHERE b.event_id = ?
ORDER BY b.booking_start, ber.booking_equipment_requirement_id;
"""

SELECT_EVENT_BOOKINGS = """
SELECT b.booking_id,
       b.booking_id AS event_slot_id,
       b.room_id,
       b.booking_status,
       b.created_at,
       b.cancel_reason,
       b.booking_start,
       b.booking_finish,
       b.participant_count
FROM booking.bookings b
WHERE b.event_id = ?
ORDER BY b.booking_id;
"""

INSERT_EVENT = """
INSERT INTO booking.events (event_title, organizer_id, event_type, event_status)
OUTPUT INSERTED.event_id, INSERTED.event_title, INSERTED.organizer_id, INSERTED.event_type, INSERTED.event_status
VALUES (?, ?, ?, ?);
"""

INSERT_EVENT_SLOT_RETURN_ID = """
INSERT INTO booking.bookings (event_id, room_id, booking_start, booking_finish, participant_count, booking_status, cancel_reason)
OUTPUT INSERTED.booking_id
VALUES (?, NULL, ?, ?, ?, 1, NULL);
"""

INSERT_EVENT_SLOT_EQUIPMENT_REQUIREMENT = """
INSERT INTO booking.booking_equipment_requirements (booking_id, equipment_id, required_quantity)
VALUES (?, ?, ?);
"""

UPDATE_EVENT_PARTICIPANT_COUNT = """
UPDATE booking.bookings
SET participant_count = ?
WHERE booking_id = ?
  AND event_id = ?;
"""

DELETE_EVENT_SLOT_EQUIPMENT_REQUIREMENTS_BY_SLOT = """
DELETE FROM booking.booking_equipment_requirements
WHERE booking_id = ?;
"""

SELECT_AVAILABLE_ROOMS = """
SELECT r.room_id,
       r.room_building,
       r.room_number,
       r.room_floor,
       r.room_capacity,
       r.room_type,
       r.dept_id,
       conflict.has_conflict AS is_busy
FROM booking.rooms r
JOIN booking.bookings target ON target.event_id = ? AND target.booking_id = ?
CROSS APPLY (
    SELECT CASE WHEN EXISTS (
        SELECT 1
        FROM booking.bookings b
        WHERE b.room_id = r.room_id
          AND b.booking_status = 2
          AND b.booking_id <> target.booking_id
          AND b.booking_start < target.booking_finish
          AND b.booking_finish > target.booking_start
    ) THEN 1 ELSE 0 END AS has_conflict
) conflict
WHERE r.room_capacity >= target.participant_count
  AND (? IS NULL OR r.room_type = ?)
  AND NOT EXISTS (
      SELECT 1
      FROM booking.booking_equipment_requirements req_source
      LEFT JOIN booking.room_equipment re
        ON re.room_id = r.room_id
       AND re.equipment_id = req_source.equipment_id
      WHERE req_source.booking_id = target.booking_id
        AND (re.room_equipment_id IS NULL OR re.quantity < req_source.required_quantity)
  )
  AND (
      r.dept_id IS NULL
      OR NOT EXISTS (
          SELECT 1
          FROM booking.room_access_rules rar0
          WHERE rar0.room_id = r.room_id
      )
      OR EXISTS (
          SELECT 1
          FROM booking.user_department_roles udr_admin
          WHERE udr_admin.user_id = ?
            AND udr_admin.role_id = 4
      )
      OR EXISTS (
          SELECT 1
          FROM booking.room_access_rules rar
          JOIN booking.user_department_roles udr
            ON udr.user_id = ?
           AND udr.dept_id = rar.dept_id
           AND udr.role_id = rar.role_id
          WHERE rar.room_id = r.room_id
            AND rar.access_type = 1
      )
  )
ORDER BY conflict.has_conflict, r.room_capacity, r.room_building, r.room_number;
"""

SELECT_SLOT_EXISTS_FOR_EVENT = """
SELECT 1
FROM booking.bookings
WHERE booking_id = ?
  AND event_id = ?
  AND booking_status IN (1, 2, 3);
"""

SELECT_CAN_BOOK_ROOM = """
SELECT CASE
         WHEN EXISTS (
             SELECT 1
             FROM booking.user_department_roles udr_admin
             WHERE udr_admin.user_id = ?
               AND udr_admin.role_id = 4
         ) THEN 1
         WHEN EXISTS (
             SELECT 1
             FROM booking.rooms r
             WHERE r.room_id = ?
               AND r.dept_id IS NULL
         ) THEN 1
         WHEN NOT EXISTS (
             SELECT 1 FROM booking.room_access_rules rar0 WHERE rar0.room_id = ?
         ) THEN 1
         WHEN EXISTS (
             SELECT 1
             FROM booking.room_access_rules rar
             JOIN booking.user_department_roles udr
               ON udr.user_id = ?
              AND udr.dept_id = rar.dept_id
              AND udr.role_id = rar.role_id
             WHERE rar.room_id = ?
               AND rar.access_type = 1
         ) THEN 1
         ELSE 0
       END AS can_book;
"""

SELECT_ROOM_FITS_EVENT_SLOT = """
SELECT 1
FROM booking.rooms r
JOIN booking.bookings target ON target.event_id = ? AND target.booking_id = ?
WHERE r.room_id = ?
  AND r.room_capacity >= target.participant_count
  AND (? IS NULL OR r.room_type = ?)
  AND NOT EXISTS (
      SELECT 1
      FROM booking.booking_equipment_requirements req_source
      LEFT JOIN booking.room_equipment re
        ON re.room_id = r.room_id
       AND re.equipment_id = req_source.equipment_id
      WHERE req_source.booking_id = target.booking_id
        AND (re.room_equipment_id IS NULL OR re.quantity < req_source.required_quantity)
  );
"""

SELECT_ROOM_TIME_CONFLICT = """
SELECT CASE WHEN EXISTS (
    SELECT 1
    FROM booking.bookings b WITH (UPDLOCK, HOLDLOCK)
    JOIN booking.bookings target_slot ON target_slot.booking_id = ?
    WHERE b.room_id = ?
      AND b.booking_status = 2
      AND b.booking_id <> target_slot.booking_id
      AND b.booking_start < target_slot.booking_finish
      AND b.booking_finish > target_slot.booking_start
) THEN 1 ELSE 0 END AS has_conflict;
"""

COUNT_CONFIRMED_BOOKINGS_FOR_EVENT = """
SELECT COUNT(1)
FROM booking.bookings b
WHERE b.event_id = ?
  AND b.booking_status = 2;
"""

COUNT_QUEUED_BOOKINGS_OVERLAP_FOR_ROOM_AND_SLOT = """
SELECT COUNT(1)
FROM booking.bookings qb
JOIN booking.bookings target ON target.booking_id = ?
WHERE qb.room_id = ?
  AND qb.booking_status = 3
  AND qb.booking_start < target.booking_finish
  AND qb.booking_finish > target.booking_start;
"""

UPDATE_EVENT_STATUS = """
UPDATE booking.events
SET event_status = ?
WHERE event_id = ?;
"""

SET_SERIALIZABLE = "SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;"

INSERT_BOOKING_RETURN_FULL = """
UPDATE booking.bookings
SET room_id = ?,
    booking_status = ?,
    cancel_reason = NULL,
    created_at = SYSDATETIME()
OUTPUT INSERTED.booking_id,
       INSERTED.booking_id AS event_slot_id,
       INSERTED.room_id,
       INSERTED.booking_status,
       INSERTED.created_at,
       INSERTED.cancel_reason
WHERE booking_id = ?;
"""

UPDATE_EVENT_SLOT_ASSIGNMENT_RETURN_ID = """
UPDATE booking.bookings
SET room_id = ?,
    booking_status = ?,
    cancel_reason = NULL,
    created_at = SYSDATETIME()
OUTPUT INSERTED.booking_id
WHERE booking_id = ?
  AND event_id = ?;
"""

SELECT_EVENT_ORGANIZER_AND_TITLE = """
SELECT organizer_id, event_title
FROM booking.events
WHERE event_id = ?;
"""

SELECT_EVENT_FOR_UPDATE = """
SELECT event_id, organizer_id, event_title
FROM booking.events
WHERE event_id = ?;
"""

CANCEL_EVENT_BOOKINGS = """
UPDATE b
SET b.booking_status = ?,
    b.cancel_reason = COALESCE(?, b.cancel_reason)
FROM booking.bookings b
WHERE b.event_id = ?
  AND b.booking_status IN (1, 2, 3);
"""

SELECT_QUEUED_BOOKINGS_AFFECTED_BY_EVENT_CANCELLATION = """
SELECT DISTINCT
       qb.booking_id,
       qb.booking_id AS event_slot_id,
       qb.event_id,
       qb.booking_start AS slot_start,
       qb.booking_finish AS slot_finish,
       qb.room_id,
       qb.created_at,
       qe.event_title,
       qe.organizer_id,
       r.room_building,
       r.room_number
FROM booking.bookings cb
JOIN booking.bookings qb WITH (UPDLOCK, HOLDLOCK) ON qb.room_id = cb.room_id
JOIN booking.events qe ON qe.event_id = qb.event_id
JOIN booking.rooms r ON r.room_id = qb.room_id
WHERE cb.event_id = ?
  AND cb.booking_status = 2
  AND qb.booking_status = 3
  AND qb.event_id <> ?
  AND qb.booking_start < cb.booking_finish
  AND qb.booking_finish > cb.booking_start
ORDER BY qb.created_at, qb.booking_id;
"""

UPDATE_BOOKING_TO_CONFIRMED_IF_QUEUED = """
UPDATE booking.bookings
SET booking_status = 2,
    cancel_reason = NULL
WHERE booking_id = ?
  AND booking_status = 3;
"""

UPDATE_EVENT_SLOT_TIME = """
UPDATE booking.bookings
SET booking_start = ?, booking_finish = ?
WHERE booking_id = ? AND event_id = ?;
"""

CANCEL_BOOKINGS_DUE_TO_RESCHEDULE = """
UPDATE booking.bookings
SET booking_status = 1,
    room_id = NULL,
    cancel_reason = 'Reset due to event reschedule'
WHERE event_id = ?
  AND booking_status IN (1, 2, 3);
"""

SELECT_NOTIFICATIONS_BY_USER = """
SELECT notification_id, user_id, created_at, notification_type, title, message_text, is_read
FROM booking.notifications
WHERE user_id = ?
ORDER BY created_at DESC, notification_id DESC;
"""

DELETE_NOTIFICATION_BY_ID_AND_USER = """
DELETE FROM booking.notifications
WHERE notification_id = ? AND user_id = ?;
"""
