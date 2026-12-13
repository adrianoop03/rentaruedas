from functools import wraps

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from .models.user import get_user_by_id, user_to_dict


def _serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="rentaruedas-auth",
    )


def create_access_token(user):
    return _serializer().dumps({"user_id": user["id"]})


def _authenticated_user():
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None

    try:
        payload = _serializer().loads(
            token,
            max_age=current_app.config["TOKEN_MAX_AGE_SECONDS"],
        )
    except (BadSignature, SignatureExpired):
        return None

    user = get_user_by_id(payload.get("user_id"))
    return user_to_dict(user) if user else None


def token_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = _authenticated_user()
        if user is None:
            return jsonify({"error": "Inicia sesion para continuar."}), 401
        g.current_user = user
        return view(*args, **kwargs)

    return wrapped


def role_required(role):
    def decorator(view):
        @wraps(view)
        @token_required
        def wrapped(*args, **kwargs):
            if g.current_user["role"] != role:
                return jsonify({"error": "No tienes permiso para esta operacion."}), 403
            return view(*args, **kwargs)

        return wrapped

    return decorator
