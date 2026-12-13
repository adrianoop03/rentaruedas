import math

from flask import Blueprint, jsonify, request

from ..services.recommendation_service import (
    MINIMUM_MODEL_YEAR,
    get_recommendations,
)


recommendations = Blueprint("recommendations", __name__)
ALLOWED_USES = {"ciudad", "familiar", "trabajo", "carga", "mixto"}


@recommendations.post("/recommendations")
def create_recommendations():
    if not request.is_json:
        return jsonify({"error": "El contenido debe ser JSON."}), 415

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Se esperaba un objeto JSON."}), 400

    passengers = data.get("passengers")
    usage = data.get("usage")
    budget = data.get("budget_ars_per_day")

    if isinstance(passengers, bool) or not isinstance(passengers, int) or passengers < 1:
        return jsonify({"error": "'passengers' debe ser un entero mayor que cero."}), 400
    if not isinstance(usage, str) or usage not in ALLOWED_USES:
        return jsonify(
            {"error": "'usage' debe ser ciudad, familiar, trabajo, carga o mixto."}
        ), 400
    if (
        isinstance(budget, bool)
        or not isinstance(budget, (int, float))
        or (isinstance(budget, float) and not math.isfinite(budget))
        or budget <= 0
        or budget > 9_223_372_036_854_775_807
    ):
        return jsonify({"error": "'budget_ars_per_day' debe ser un numero positivo."}), 400

    return jsonify(
        {
            "mode": "local_rules",
            "minimum_model_year": MINIMUM_MODEL_YEAR,
            "recommendations": get_recommendations(passengers, usage, budget),
        }
    )
