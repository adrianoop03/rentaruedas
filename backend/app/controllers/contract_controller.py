from flask import Blueprint, g, jsonify, request

from ..database import get_db
from ..models.contract import contract_to_dict, list_contracts
from ..security import role_required
from ..services.contract_service import (
    ContractError,
    acknowledge_pickup,
    create_contract,
    register_payment,
    return_vehicle,
)
from ..services.mercadopago_service import (
    MercadoPagoError,
    create_checkout_preference,
    verify_checkout_payment,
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


@contracts.post("/contracts/<int:contract_id>/pickup-acknowledgment")
@role_required("client")
def pickup_acknowledgment(contract_id):
    data = request.get_json(silent=True)
    if (
        not isinstance(data, dict)
        or data.get("accepted") is not True
        or data.get("full_name") != g.current_user["full_name"]
    ):
        return jsonify({"error": "Confirma la aceptación con el nombre de tu cuenta."}), 400
    try:
        contract = acknowledge_pickup(
            contract_id,
            g.current_user["id"],
            g.current_user["full_name"],
        )
    except ContractError as error:
        message = str(error)
        status = 404 if "No se encontro" in message else 400
        return jsonify({"error": message}), status
    return jsonify({"contract": contract_to_dict(contract)})


@contracts.post("/contracts/<int:contract_id>/mercadopago/preference")
@role_required("client")
def mercadopago_preference(contract_id):
    try:
        preference = create_checkout_preference(contract_id, g.current_user["id"])
    except MercadoPagoError as error:
        return jsonify({"error": str(error)}), error.status_code
    return jsonify(preference), 201


@contracts.post("/contracts/<int:contract_id>/mercadopago/verify")
@role_required("client")
def mercadopago_verify(contract_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Se esperaba un objeto JSON."}), 400
    try:
        result = verify_checkout_payment(
            contract_id,
            g.current_user["id"],
            data.get("payment_id"),
            data.get("external_reference"),
        )
    except MercadoPagoError as error:
        return jsonify({"error": str(error)}), error.status_code
    response = {"status": result["status"]}
    if result["contract"]:
        response["contract"] = contract_to_dict(result["contract"])
    return jsonify(response)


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
