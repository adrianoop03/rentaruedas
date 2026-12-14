from datetime import datetime, timezone

from ..database import get_db


def get_vehicle(vehicle_id):
    return get_db().execute(
        "SELECT * FROM vehicles WHERE id = ?",
        (vehicle_id,),
    ).fetchone()


def list_vehicles(include_inactive=False):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if include_inactive:
        return get_db().execute(
            """
            SELECT v.*,
                   CASE WHEN EXISTS (
                       SELECT 1 FROM reservations r
                       WHERE r.vehicle_id = v.id
                         AND r.status = 'confirmed'
                         AND r.pickup_at <= ?
                         AND r.return_at > ?
                   ) THEN 'rented' ELSE v.status END AS display_status
            FROM vehicles v
            ORDER BY v.brand, v.model
            """,
            (now, now),
        ).fetchall()
    return get_db().execute(
        """
        SELECT v.*,
               CASE WHEN EXISTS (
                   SELECT 1 FROM reservations r
                   WHERE r.vehicle_id = v.id
                     AND r.status = 'confirmed'
                     AND r.pickup_at <= ?
                     AND r.return_at > ?
               ) THEN 'rented' ELSE v.status END AS display_status
        FROM vehicles v
        WHERE v.active = 1 AND v.status = 'available'
        ORDER BY v.brand, v.model
        """,
        (now, now),
    ).fetchall()


def create_vehicle(data):
    database = get_db()
    cursor = database.execute(
        """
        INSERT INTO vehicles (
            brand, model, year, category, fuel_type, transmission, passengers, uses,
            daily_rate_ars, available, is_demo, status, active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, 'available', 1)
        """,
        (
            data["brand"],
            data["model"],
            data["year"],
            data["category"],
            data["fuel_type"],
            data["transmission"],
            data["passengers"],
            data["uses_json"],
            data["daily_rate_ars"],
        ),
    )
    database.commit()
    return get_vehicle(cursor.lastrowid)


def update_vehicle(vehicle_id, data):
    database = get_db()
    database.execute(
        """
        UPDATE vehicles
        SET brand = ?, model = ?, year = ?, category = ?, fuel_type = ?, transmission = ?, passengers = ?,
            uses = ?, daily_rate_ars = ?, status = ?, available = ?
        WHERE id = ?
        """,
        (
            data["brand"],
            data["model"],
            data["year"],
            data["category"],
            data["fuel_type"],
            data["transmission"],
            data["passengers"],
            data["uses_json"],
            data["daily_rate_ars"],
            data["status"],
            int(data["status"] == "available"),
            vehicle_id,
        ),
    )
    database.commit()
    return get_vehicle(vehicle_id)


def deactivate_vehicle(vehicle_id):
    database = get_db()
    database.execute(
        "UPDATE vehicles SET active = 0, available = 0 WHERE id = ?",
        (vehicle_id,),
    )
    database.commit()


def has_active_reservations(vehicle_id):
    row = get_db().execute(
        """
        SELECT 1 FROM reservations
        WHERE vehicle_id = ? AND status = 'confirmed'
        LIMIT 1
        """,
        (vehicle_id,),
    ).fetchone()
    return row is not None
