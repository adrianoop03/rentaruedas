from flask import Blueprint, jsonify

from ..db import get_db
from ..models.vehicle import vehicle_to_dict


vehicles = Blueprint("vehicles", __name__)


@vehicles.get("/vehicles")
def list_vehicles():
    rows = get_db().execute(
        "SELECT * FROM vehicles ORDER BY brand, model"
    ).fetchall()
    return jsonify({"vehicles": [vehicle_to_dict(vehicle) for vehicle in rows]})
