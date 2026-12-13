from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from ..database import get_db
from ..models.reservation import get_reservation


ARGENTINA_TZ = ZoneInfo("America/Argentina/Buenos_Aires")
SLOT_DURATION = timedelta(hours=1)
CANCELLATION_NOTICE = timedelta(hours=12)


class ReservationError(ValueError):
    pass


def parse_datetime(value, field_name):
    if not isinstance(value, str):
        raise ReservationError(f"'{field_name}' debe incluir fecha, hora y zona horaria.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ReservationError(f"'{field_name}' no tiene un formato de fecha valido.") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ReservationError(f"'{field_name}' debe incluir zona horaria.")
    return parsed.astimezone(timezone.utc)


def normalize_datetime(value):
    return value.isoformat(timespec="seconds")


def rental_days(pickup_at, return_at):
    local_pickup = pickup_at.astimezone(ARGENTINA_TZ)
    local_return = return_at.astimezone(ARGENTINA_TZ)
    return (local_return.date() - local_pickup.date()).days + 1


def _has_conflict(database, vehicle_id, pickup_at, return_at):
    active_reservations = database.execute(
        """
        SELECT pickup_at, return_at FROM reservations
        WHERE vehicle_id = ? AND status = 'confirmed'
        """,
        (vehicle_id,),
    ).fetchall()
    requested_end = return_at + SLOT_DURATION
    for reservation in active_reservations:
        existing_start = datetime.fromisoformat(reservation["pickup_at"])
        existing_end = datetime.fromisoformat(reservation["return_at"]) + SLOT_DURATION
        if pickup_at < existing_end and existing_start < requested_end:
            return True
    return False


def has_vehicle_conflict(vehicle_id, pickup_at, return_at):
    return _has_conflict(get_db(), vehicle_id, pickup_at, return_at)


def create_reservation(user_id, data):
    if not isinstance(data, dict):
        raise ReservationError("Se esperaba un objeto JSON.")
    vehicle_id = data.get("vehicle_id")
    if isinstance(vehicle_id, bool) or not isinstance(vehicle_id, int) or vehicle_id < 1:
        raise ReservationError("'vehicle_id' debe ser un identificador valido.")

    pickup_at = parse_datetime(data.get("pickup_at"), "pickup_at")
    return_at = parse_datetime(data.get("return_at"), "return_at")
    now = datetime.now(timezone.utc)
    if pickup_at < now:
        raise ReservationError("La fecha de retiro no puede estar en el pasado.")
    if return_at <= pickup_at:
        raise ReservationError("La devolucion debe ser posterior al retiro.")

    database = get_db()
    vehicle = database.execute(
        "SELECT * FROM vehicles WHERE id = ? AND active = 1",
        (vehicle_id,),
    ).fetchone()
    if not vehicle:
        raise ReservationError("No se encontro el vehiculo.")
    if vehicle["status"] != "available":
        raise ReservationError("El vehiculo no esta disponible para reservar.")

    try:
        database.execute("BEGIN IMMEDIATE")
        if _has_conflict(database, vehicle_id, pickup_at, return_at):
            raise ReservationError("El vehiculo ya esta reservado en ese horario.")
        cursor = database.execute(
            """
            INSERT INTO reservations (
                user_id, vehicle_id, pickup_at, return_at, daily_rate_ars
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                vehicle_id,
                normalize_datetime(pickup_at),
                normalize_datetime(return_at),
                vehicle["daily_rate_ars"],
            ),
        )
        database.commit()
    except Exception:
        database.rollback()
        raise
    return get_reservation(cursor.lastrowid)


def cancel_reservation(reservation_id, user_id):
    database = get_db()
    reservation = database.execute(
        """
        SELECT r.*, c.id AS contract_id
        FROM reservations r
        LEFT JOIN contracts c ON c.reservation_id = r.id
        WHERE r.id = ?
        """,
        (reservation_id,),
    ).fetchone()
    if not reservation:
        raise ReservationError("No se encontro la reserva.")
    if reservation["user_id"] != user_id:
        raise ReservationError("Solo puedes cancelar tus propias reservas.")
    if reservation["status"] != "confirmed":
        raise ReservationError("La reserva ya no se puede cancelar.")
    if reservation["contract_id"] is not None:
        raise ReservationError("La reserva ya tiene un contrato y no se puede cancelar.")

    pickup_at = datetime.fromisoformat(reservation["pickup_at"])
    if pickup_at - datetime.now(timezone.utc) < CANCELLATION_NOTICE:
        raise ReservationError("La cancelacion debe realizarse al menos 12 horas antes del retiro.")

    database.execute(
        "UPDATE reservations SET status = 'cancelled' WHERE id = ?",
        (reservation_id,),
    )
    database.commit()
    return get_reservation(reservation_id)
