import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_ROOT / ".env")

database_path = Path(
    os.environ.get(
        "RENTARUEDAS_DATABASE",
        str(BACKEND_ROOT / "instance" / "rentaruedas.sqlite3"),
    )
)
if not database_path.is_absolute():
    database_path = BACKEND_ROOT / database_path


class Config:
    DATABASE = str(database_path)
    MAX_LICENSE_FILE_SIZE = 5 * 1024 * 1024
    MAX_CONTENT_LENGTH = MAX_LICENSE_FILE_SIZE + 64 * 1024
    SECRET_KEY = os.environ.get(
        "RENTARUEDAS_SECRET_KEY",
        "local-development-key-change-before-deployment",
    )
    TOKEN_MAX_AGE_SECONDS = 8 * 60 * 60
    SEED_DEMO_DATA = True
    MERCADOPAGO_ACCESS_TOKEN = os.environ.get("MERCADOPAGO_ACCESS_TOKEN", "")
    MERCADOPAGO_RETURN_URL = os.environ.get(
        "MERCADOPAGO_RETURN_URL",
        "http://127.0.0.1:5173",
    )
