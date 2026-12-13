from flask import Blueprint


api = Blueprint("api", __name__)
from .auth_routes import blueprint as auth
from .contract_routes import blueprint as contracts
from .health_routes import health
from .recommendations_routes import blueprint as recommendations
from .reservation_routes import blueprint as reservations
from .vehicle_routes import blueprint as vehicles

api.register_blueprint(health)
api.register_blueprint(auth)
api.register_blueprint(vehicles)
api.register_blueprint(reservations)
api.register_blueprint(contracts)
api.register_blueprint(recommendations)
