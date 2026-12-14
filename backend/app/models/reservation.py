from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


ARGENTINA_TZ = ZoneInfo("America/Argentina/Buenos_Aires")

from ..database import get_db


def reservation_to_dict(reservation):
    pickup_at = datetime.fromisoformat(reservation["pickup_at"])
    return_at = datetime.fromisoformat(reservation["return_at"])
    pickup_date = pickup_at.astimezone(ARGENTINA_TZ).date()
    return_date = return_at.astimezone(ARGENTINA_TZ).date()
    rental_days = max(1, (return_date - pickup_date).days + 1)
    return {
        "id": reservation["id"],
        "user_id": reservation["user_id"],
        "customer_name": reservation["customer_name"],
        "vehicle_id": reservation["vehicle_id"],
        "vehicle": f"{reservation['brand']} {reservation['model']}",
        "pickup_at": reservation["pickup_at"],
        "pickup_window_end": (pickup_at + timedelta(hours=1)).isoformat(timespec="seconds"),
        "return_at": reservation["return_at"],
        "return_window_end": (return_at + timedelta(hours=1)).isoformat(timespec="seconds"),
        "daily_rate_ars": reservation["daily_rate_ars"],
        "rental_days": rental_days,
        "estimated_total_ars": reservation["daily_rate_ars"] * rental_days,
        "status": reservation["status"],
        "contract_id": reservation["contract_id"],
        "contract_acknowledged_at": reservation["contract_acknowledged_at"],
        "contract_balance_ars": reservation["contract_balance_ars"],
        "created_at": reservation["created_at"],
    }


def get_reservation(reservation_id):
    return get_db().execute(
        """
        SELECT r.*, u.full_name AS customer_name, v.brand, v.model,
               c.id AS contract_id,
               c.pickup_acknowledged_at AS contract_acknowledged_at,
               CASE WHEN c.id IS NULL THEN NULL ELSE
                   c.total_ars - COALESCE((
                       SELECT SUM(p.amount_ars) FROM payments p
                       WHERE p.contract_id = c.id
                   ), 0)
               END AS contract_balance_ars
        FROM reservations r
        JOIN users u ON u.id = r.user_id
        JOIN vehicles v ON v.id = r.vehicle_id
        LEFT JOIN contracts c ON c.reservation_id = r.id
        WHERE r.id = ?
        """,
        (reservation_id,),
    ).fetchone()


def list_reservations(user_id=None):
    database = get_db()
    if user_id is None:
        rows = database.execute(
            """
            SELECT r.*, u.full_name AS customer_name, v.brand, v.model,
                   c.id AS contract_id,
                   c.pickup_acknowledged_at AS contract_acknowledged_at,
                   CASE WHEN c.id IS NULL THEN NULL ELSE
                       c.total_ars - COALESCE((
                           SELECT SUM(p.amount_ars) FROM payments p
                           WHERE p.contract_id = c.id
                       ), 0)
                   END AS contract_balance_ars
            FROM reservations r
            JOIN users u ON u.id = r.user_id
            JOIN vehicles v ON v.id = r.vehicle_id
            LEFT JOIN contracts c ON c.reservation_id = r.id
            ORDER BY r.pickup_at DESC
            """
        )
    else:
        rows = database.execute(
            """
            SELECT r.*, u.full_name AS customer_name, v.brand, v.model,
                   c.id AS contract_id,
                   c.pickup_acknowledged_at AS contract_acknowledged_at,
                   CASE WHEN c.id IS NULL THEN NULL ELSE
                       c.total_ars - COALESCE((
                           SELECT SUM(p.amount_ars) FROM payments p
                           WHERE p.contract_id = c.id
                       ), 0)
                   END AS contract_balance_ars
            FROM reservations r
            JOIN users u ON u.id = r.user_id
            JOIN vehicles v ON v.id = r.vehicle_id
            LEFT JOIN contracts c ON c.reservation_id = r.id
            WHERE r.user_id = ?
            ORDER BY r.pickup_at DESC
            """,
            (user_id,),
        )
    return rows.fetchall()
