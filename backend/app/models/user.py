from ..database import get_db


def get_user_by_email(email):
    return get_db().execute(
        "SELECT * FROM users WHERE email = ? COLLATE NOCASE",
        (email,),
    ).fetchone()


def get_user_by_id(user_id):
    return get_db().execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def create_user(full_name, email, password_hash, role="client"):
    database = get_db()
    cursor = database.execute(
        """
        INSERT INTO users (full_name, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (full_name, email, password_hash, role),
    )
    database.commit()
    return get_user_by_id(cursor.lastrowid)


def user_to_dict(user):
    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "role": user["role"],
        "driver_license_filename": user["driver_license_filename"],
        "driver_license_uploaded_at": user["driver_license_uploaded_at"],
        "has_driver_license": bool(user["driver_license_storage_name"]),
    }
