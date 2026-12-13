import os
from pathlib import Path

from flask import Flask

from .db import close_db, init_db
from .routes import api


def create_app(test_config=None):
    app = Flask(__name__)
    project_root = Path(__file__).resolve().parents[2]
    database_path = project_root / "instance" / "rentaruedas.sqlite3"

    app.config.from_mapping(
        DATABASE=os.environ.get("RENTARUEDAS_DATABASE", str(database_path)),
        SEED_DEMO_DATA=True,
    )
    if test_config is not None:
        app.config.update(test_config)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    app.register_blueprint(api, url_prefix="/api")

    with app.app_context():
        init_db()

    return app
