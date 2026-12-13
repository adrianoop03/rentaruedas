import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from ..models.user import create_user, get_user_by_email
from ..security import create_access_token


class AuthError(ValueError):
    pass


def register_client(full_name, email, password):
    full_name = full_name.strip()
    email = email.strip().lower()
    if len(full_name) < 2 or len(full_name) > 100:
        raise AuthError("Ingresa tu nombre completo.")
    if email.count("@") != 1 or len(email) > 254 or not email.split("@")[0] or not email.split("@")[1]:
        raise AuthError("Ingresa un correo valido.")
    if len(password) < 8 or len(password) > 128:
        raise AuthError("La contrasena debe tener entre 8 y 128 caracteres.")
    if get_user_by_email(email):
        raise AuthError("Ya existe una cuenta con ese correo.")

    try:
        user = create_user(
            full_name,
            email,
            generate_password_hash(password),
        )
    except sqlite3.IntegrityError as error:
        raise AuthError("Ya existe una cuenta con ese correo.") from error
    return user


def authenticate(email, password):
    user = get_user_by_email(email.strip())
    if not user or not check_password_hash(user["password_hash"], password):
        raise AuthError("Correo o contrasena incorrectos.")
    return user, create_access_token(user)
