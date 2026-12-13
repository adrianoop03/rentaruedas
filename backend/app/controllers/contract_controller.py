from flask import Blueprint, jsonify, request

from ..database import get_db
from ..models.contract import contract_to_dict, list_contracts
from ..security import role_required
from ..services.contract_service import (
    ContractError,
    create_contract,
    register_payment,
    return_vehicle,
)


contracts = Blueprint("contracts", __name__)


@contracts.get("/contracts")
@role_required("admin")
def list_all():
    return jsonify(
        {"contracts": [contract_to_dict(row) for row in list_contracts()]}
    )


@contracts.post("/reservations/<int:reservation_id>/contract")
@role_required("admin")
def create(reservation_id):
    try:
        contract = create_contract(reservation_id)
    except ContractError as error:
        message = str(error)
        status = 404 if "No se encontro" in message else 400
        return jsonify({"error": message}), status
    return jsonify({"contract": contract_to_dict(contract)}), 201


@contracts.post("/contracts/<int:contract_id>/payments")
@role_required("admin")
def payment(contract_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Se esperaba un objeto JSON."}), 400
    try:
        contract = register_payment(
            contract_id,
            data.get("amount_ars"),
            data.get("method"),
        )
    except ContractError as error:
        message = str(error)
        status = 404 if "No se encontro" in message else 400
        return jsonify({"error": message}), status
    return jsonify({"contract": contract_to_dict(contract)})


@contracts.post("/contracts/<int:contract_id>/return")
@role_required("admin")
def close(contract_id):
    try:
        contract = return_vehicle(
            contract_id,
            request.get_json(silent=True),
        )
    except ContractError as error:
        message = str(error)
        status = 404 if "No se encontro" in message else 400
        return jsonify({"error": message}), status
    return jsonify({"contract": contract_to_dict(contract)})
