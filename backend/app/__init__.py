import click
from flask import Flask
from werkzeug.security import generate_password_hash

from .config import Config
from .database import close_db, init_db
from .models.user import create_user, get_user_by_email
from .routes import api


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config is not None:
        app.config.update(test_config)

    from pathlib import Path

    if not test_config or "LICENSE_UPLOAD_DIRECTORY" not in test_config:
        app.config["LICENSE_UPLOAD_DIRECTORY"] = str(
            Path(app.config["DATABASE"]).parent / "licenses"
        )
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    app.register_blueprint(api, url_prefix="/api")
    _register_cli_commands(app)

    with app.app_context():
        init_db()

    return app


def _register_cli_commands(app):
    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.option("--name", prompt="Nombre")
    def create_admin(email, name):
        if not name.strip():
            raise click.ClickException("El nombre es obligatorio.")
        if get_user_by_email(email):
            raise click.ClickException("Ya existe una cuenta con ese correo.")
        password = click.prompt(
            "Contrasena (minimo 8 caracteres)",
            hide_input=True,
            confirmation_prompt=True,
        )
        if len(password) < 8:
            raise click.ClickException("La contrasena debe tener al menos 8 caracteres.")
        user = create_user(
            name.strip(),
            email.strip().lower(),
            generate_password_hash(password),
            role="admin",
        )
        click.echo(f"Administrador creado: {user['email']}")
