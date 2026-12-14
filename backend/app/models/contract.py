from ..database import get_db


def list_contracts():
    return get_db().execute(
        """
        SELECT c.*, r.user_id, r.vehicle_id, r.pickup_at, r.daily_rate_ars,
               u.full_name AS customer_name, v.brand, v.model
        FROM contracts c
        JOIN reservations r ON r.id = c.reservation_id
        JOIN users u ON u.id = r.user_id
        JOIN vehicles v ON v.id = r.vehicle_id
        ORDER BY c.created_at DESC
        """
    ).fetchall()


def get_contract(contract_id):
    return get_db().execute(
        """
        SELECT c.*, r.user_id, r.vehicle_id, r.pickup_at, r.daily_rate_ars,
               u.full_name AS customer_name, v.brand, v.model
        FROM contracts c
        JOIN reservations r ON r.id = c.reservation_id
        JOIN users u ON u.id = r.user_id
        JOIN vehicles v ON v.id = r.vehicle_id
        WHERE c.id = ?
        """,
        (contract_id,),
    ).fetchone()


def contract_to_dict(contract):
    database = get_db()
    payments = database.execute(
        """
        SELECT id, amount_ars, method, created_at
        FROM payments WHERE contract_id = ? ORDER BY id
        """,
        (contract["id"],),
    ).fetchall()
    paid = sum(payment["amount_ars"] for payment in payments)
    return {
        "id": contract["id"],
        "reservation_id": contract["reservation_id"],
        "customer_name": contract["customer_name"],
        "vehicle_id": contract["vehicle_id"],
        "vehicle": f"{contract['brand']} {contract['model']}",
        "pickup_at": contract["pickup_at"],
        "daily_rate_ars": contract["daily_rate_ars"],
        "total_ars": contract["total_ars"],
        "paid_ars": paid,
        "balance_ars": contract["total_ars"] - paid,
        "status": contract["status"],
        "pickup_acknowledged_at": contract["pickup_acknowledged_at"],
        "pickup_acknowledged_by": contract["pickup_acknowledged_by"],
        "return_at": contract["return_at"],
        "return_condition": contract["return_condition"],
        "payments": [dict(payment) for payment in payments],
    }
