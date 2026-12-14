import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app
from werkzeug.utils import secure_filename

from ..database import get_db
from ..models.user import get_user_by_id


class LicenseUploadError(ValueError):
    pass


def _file_extension_and_signature(filename, content):
    safe_name = secure_filename(filename)
    extension = Path(safe_name).suffix.lower()
    signatures = {
        ".pdf": content.startswith(b"%PDF-"),
        ".jpg": content.startswith(b"\xff\xd8\xff"),
        ".jpeg": content.startswith(b"\xff\xd8\xff"),
        ".png": content.startswith(b"\x89PNG\r\n\x1a\n"),
    }
    if not safe_name or extension not in signatures:
        raise LicenseUploadError("El archivo debe ser PDF, JPG o PNG.")
    if not content:
        raise LicenseUploadError("El archivo está vacío.")
    if not signatures[extension]:
        raise LicenseUploadError("El contenido no coincide con el formato del archivo.")
    return safe_name, extension


def save_driver_license(user_id, uploaded_file):
    if not uploaded_file or not uploaded_file.filename:
        raise LicenseUploadError("Seleccioná un archivo para cargar.")

    content = uploaded_file.stream.read(current_app.config["MAX_LICENSE_FILE_SIZE"] + 1)
    if len(content) > current_app.config["MAX_LICENSE_FILE_SIZE"]:
        raise LicenseUploadError("El archivo supera el límite de 5 MB.")

    safe_name, extension = _file_extension_and_signature(uploaded_file.filename, content)
    user = get_user_by_id(user_id)
    if user is None:
        raise LicenseUploadError("No se encontró la cuenta.")

    upload_directory = Path(current_app.config["LICENSE_UPLOAD_DIRECTORY"])
    upload_directory.mkdir(parents=True, exist_ok=True)
    storage_name = f"{uuid.uuid4().hex}{extension}"
    stored_path = upload_directory / storage_name
    stored_path.write_bytes(content)

    uploaded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    database = get_db()
    try:
        database.execute(
            """
            UPDATE users
            SET driver_license_storage_name = ?,
                driver_license_filename = ?,
                driver_license_uploaded_at = ?
            WHERE id = ?
            """,
            (storage_name, safe_name, uploaded_at, user_id),
        )
        database.commit()
    except sqlite3.Error:
        stored_path.unlink(missing_ok=True)
        raise

    previous_storage_name = user["driver_license_storage_name"]
    if previous_storage_name:
        previous_path = upload_directory / previous_storage_name
        if previous_path.parent == upload_directory:
            previous_path.unlink(missing_ok=True)

    return get_user_by_id(user_id)
