from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge

from ..models.user import user_to_dict
from ..security import create_access_token, token_required
from ..services.auth_service import AuthError, authenticate, register_client
from ..services.license_service import LicenseUploadError, save_driver_license


auth = Blueprint("auth", __name__)


@auth.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Se esperaba un objeto JSON."}), 400
    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    if not all(isinstance(value, str) for value in (full_name, email, password)):
        return jsonify({"error": "Nombre, correo y contrasena son obligatorios."}), 400

    try:
        user = register_client(full_name, email, password)
    except AuthError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(
        {"user": user_to_dict(user), "access_token": create_access_token(user)}
    ), 201


@auth.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Se esperaba un objeto JSON."}), 400
    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Correo y contrasena son obligatorios."}), 400

    try:
        user, token = authenticate(email, password)
    except AuthError as error:
        return jsonify({"error": str(error)}), 401

    return jsonify({"user": user_to_dict(user), "access_token": token})


@auth.get("/me")
@token_required
def me():
    return jsonify({"user": g.current_user})


@auth.post("/me/license")
@token_required
def upload_license():
    if g.current_user["role"] != "client":
        return jsonify({"error": "Solo los clientes pueden cargar una licencia."}), 403

    try:
        user = save_driver_license(
            g.current_user["id"],
            request.files.get("license"),
        )
    except LicenseUploadError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"user": user_to_dict(user)})


@auth.errorhandler(RequestEntityTooLarge)
def request_too_large(_error):
    return jsonify({"error": "El archivo supera el límite permitido de 5 MB."}), 413
