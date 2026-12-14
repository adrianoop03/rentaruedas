import sqlite3
from datetime import datetime, timedelta, timezone

from ..database import get_db
from ..models.contract import get_contract
from .reservation_service import parse_datetime, rental_days


class ContractError(ValueError):
    pass


def create_contract(reservation_id):
    database = get_db()
    reservation = database.execute(
        "SELECT * FROM reservations WHERE id = ?",
        (reservation_id,),
    ).fetchone()
    if not reservation:
        raise ContractError("No se encontro la reserva.")
    if reservation["status"] != "confirmed":
        raise ContractError("Solo se pueden generar contratos de reservas confirmadas.")

    pickup_at = parse_datetime(reservation["pickup_at"], "pickup_at")
    return_at = parse_datetime(reservation["return_at"], "return_at")
    total = reservation["daily_rate_ars"] * rental_days(pickup_at, return_at)
    try:
        cursor = database.execute(
            """
            INSERT INTO contracts (reservation_id, total_ars)
            VALUES (?, ?)
            """,
            (reservation_id, total),
        )
        database.commit()
    except sqlite3.IntegrityError as error:
        raise ContractError("La reserva ya tiene un contrato.") from error
    return get_contract(cursor.lastrowid)


def acknowledge_pickup(contract_id, user_id, customer_name):
    database = get_db()
    contract = get_contract(contract_id)
    if not contract:
        raise ContractError("No se encontro el contrato.")
    if contract["user_id"] != user_id:
        raise ContractError("Solo el cliente titular puede aceptar este contrato.")
    if contract["status"] != "open":
        raise ContractError("Solo se puede confirmar el retiro de un contrato abierto.")
    if contract["pickup_acknowledged_at"]:
        raise ContractError("La aceptación del retiro ya fue registrada.")

    pickup_at = parse_datetime(contract["pickup_at"], "pickup_at")
    if pickup_at > datetime.now(timezone.utc):
        raise ContractError("La aceptación se registra al retirar el vehículo.")

    database.execute(
        """
        UPDATE contracts
        SET pickup_acknowledged_at = ?, pickup_acknowledged_by = ?
        WHERE id = ?
        """,
        (datetime.now(timezone.utc).isoformat(timespec="seconds"), customer_name, contract_id),
    )
    database.commit()
    return get_contract(contract_id)


def register_payment(contract_id, amount, method):
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 1:
        raise ContractError("El importe debe ser un entero positivo en pesos.")
    if not isinstance(method, str) or not method.strip():
        raise ContractError("Indica el medio de pago.")
    if len(method.strip()) > 60:
        raise ContractError("El medio de pago no puede superar 60 caracteres.")

    database = get_db()
    contract = get_contract(contract_id)
    if not contract:
        raise ContractError("No se encontro el contrato.")
    if amount > contract["total_ars"] - _paid_amount(contract_id):
        raise ContractError("El pago supera el saldo pendiente del contrato.")
    if not contract["pickup_acknowledged_at"]:
        raise ContractError("El contrato debe aceptarse al retirar el vehículo antes de registrar pagos.")

    database.execute(
        """
        INSERT INTO payments (contract_id, amount_ars, method)
        VALUES (?, ?, ?)
        """,
        (contract_id, amount, method.strip()),
    )
    database.commit()
    return get_contract(contract_id)


def _paid_amount(contract_id):
    row = get_db().execute(
        "SELECT COALESCE(SUM(amount_ars), 0) AS total FROM payments WHERE contract_id = ?",
        (contract_id,),
    ).fetchone()
    return row["total"]


def return_vehicle(contract_id, data):
    if not isinstance(data, dict):
        raise ContractError("Se esperaba un objeto JSON.")
    condition = data.get("condition")
    returned_at = data.get("returned_at")
    if not isinstance(condition, str) or not condition.strip():
        raise ContractError("Describe el estado en que se recibe el vehiculo.")
    if len(condition.strip()) > 500:
        raise ContractError("La descripcion no puede superar 500 caracteres.")
    returned_at = parse_datetime(
        returned_at or datetime.now(timezone.utc).isoformat(),
        "returned_at",
    )

    database = get_db()
    contract = get_contract(contract_id)
    if not contract:
        raise ContractError("No se encontro el contrato.")
    if contract["status"] != "open":
        raise ContractError("El contrato ya fue cerrado.")
    pickup_at = parse_datetime(contract["pickup_at"], "pickup_at")
    now = datetime.now(timezone.utc)
    if returned_at < pickup_at or returned_at > now + timedelta(minutes=5):
        raise ContractError("La fecha de devolucion no es valida.")

    database.execute(
        """
        UPDATE contracts
        SET status = 'closed', return_at = ?, return_condition = ?
        WHERE id = ?
        """,
        (returned_at.isoformat(timespec="seconds"), condition.strip(), contract_id),
    )
    database.execute(
        "UPDATE reservations SET status = 'completed' WHERE id = ?",
        (contract["reservation_id"],),
    )
    database.commit()
    return get_contract(contract_id)
