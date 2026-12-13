from flask import Blueprint, jsonify, request

from ..models.vehicle import vehicle_to_dict
from ..security import role_required
from ..services.vehicle_service import (
    VehicleError,
    add_vehicle,
    edit_vehicle,
    get_fleet,
    remove_vehicle,
)


vehicles = Blueprint("vehicles", __name__)


@vehicles.get("/vehicles")
def list_public_vehicles():
    rows = get_fleet()
    return jsonify({"vehicles": [vehicle_to_dict(row) for row in rows]})


@vehicles.get("/admin/vehicles")
@role_required("admin")
def list_admin_vehicles():
    rows = get_fleet(include_inactive=True)
    return jsonify({"vehicles": [vehicle_to_dict(row) for row in rows]})


@vehicles.post("/vehicles")
@role_required("admin")
def create():
    try:
        vehicle = add_vehicle(request.get_json(silent=True))
    except VehicleError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"vehicle": vehicle_to_dict(vehicle)}), 201


@vehicles.patch("/vehicles/<int:vehicle_id>")
@role_required("admin")
def update(vehicle_id):
    try:
        vehicle = edit_vehicle(vehicle_id, request.get_json(silent=True))
    except VehicleError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"vehicle": vehicle_to_dict(vehicle)})


@vehicles.delete("/vehicles/<int:vehicle_id>")
@role_required("admin")
def delete(vehicle_id):
    try:
        remove_vehicle(vehicle_id)
    except VehicleError as error:
        message = str(error)
        status = 404 if "No se encontro" in message else 400
        return jsonify({"error": message}), status
    return "", 204
