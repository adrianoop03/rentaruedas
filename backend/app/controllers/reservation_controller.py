from flask import Blueprint, g, jsonify, request

from ..models.reservation import list_reservations, reservation_to_dict
from ..security import role_required, token_required
from ..services.reservation_service import ReservationError, cancel_reservation, create_reservation


reservations = Blueprint("reservations", __name__)


@reservations.get("/reservations")
@token_required
def list_own_reservations():
    user_id = None if g.current_user["role"] == "admin" else g.current_user["id"]
    rows = list_reservations(user_id)
    return jsonify({"reservations": [reservation_to_dict(row) for row in rows]})


@reservations.post("/reservations")
@role_required("client")
def create():
    try:
        reservation = create_reservation(
            g.current_user["id"],
            request.get_json(silent=True),
        )
    except ReservationError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"reservation": reservation_to_dict(reservation)}), 201


@reservations.post("/reservations/<int:reservation_id>/cancel")
@role_required("client")
def cancel(reservation_id):
    try:
        reservation = cancel_reservation(reservation_id, g.current_user["id"])
    except ReservationError as error:
        status = 404 if "No se encontro" in str(error) else 400
        return jsonify({"error": str(error)}), status
    return jsonify({"reservation": reservation_to_dict(reservation)})
