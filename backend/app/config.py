import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    DATABASE = os.environ.get(
        "RENTARUEDAS_DATABASE",
        str(PROJECT_ROOT / "instance" / "rentaruedas.sqlite3"),
    )
    SECRET_KEY = os.environ.get(
        "RENTARUEDAS_SECRET_KEY",
        "local-development-key-change-before-deployment",
    )
    TOKEN_MAX_AGE_SECONDS = 8 * 60 * 60
    SEED_DEMO_DATA = True
