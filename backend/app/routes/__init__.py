from flask import Blueprint

from .health_routes import health
from .recommendations_routes import recommendations
from .vehicles_routes import vehicles


api = Blueprint("api", __name__)
api.register_blueprint(health)
api.register_blueprint(vehicles)
api.register_blueprint(recommendations)
