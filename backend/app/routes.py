import json
import math

from flask import Blueprint, jsonify, request

from .db import get_db


api = Blueprint("api", __name__)
MINIMUM_MODEL_YEAR = 2024
ALLOWED_USES = {"ciudad", "familiar", "trabajo", "carga", "mixto"}


def vehicle_to_dict(vehicle):
    return {
        "id": vehicle["id"],
        "brand": vehicle["brand"],
        "model": vehicle["model"],
        "year": vehicle["year"],
        "category": vehicle["category"],
        "passengers": vehicle["passengers"],
        "uses": json.loads(vehicle["uses"]),
        "daily_rate_ars": vehicle["daily_rate_ars"],
        "available": bool(vehicle["available"]),
        "is_demo": bool(vehicle["is_demo"]),
    }


@api.get("/health")
def health():
    return jsonify({"status": "ok"})


@api.get("/vehicles")
def list_vehicles():
    vehicles = get_db().execute(
        "SELECT * FROM vehicles ORDER BY brand, model"
    ).fetchall()
    return jsonify({"vehicles": [vehicle_to_dict(vehicle) for vehicle in vehicles]})


@api.post("/recommendations")
def recommend_vehicles():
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

    candidates = get_db().execute(
        """
        SELECT * FROM vehicles
        WHERE available = 1
          AND year >= ?
          AND passengers >= ?
          AND daily_rate_ars <= ?
        """,
        (MINIMUM_MODEL_YEAR, passengers, budget),
    ).fetchall()

    matches = [
        vehicle_to_dict(vehicle)
        for vehicle in candidates
        if usage in json.loads(vehicle["uses"])
    ]
    matches.sort(key=lambda vehicle: (vehicle["daily_rate_ars"], vehicle["brand"], vehicle["model"]))

    recommendations = [
        {
            **vehicle,
            "explanation": (
                f"Modelo {vehicle['year']}, disponible para {passengers} o mas personas; "
                f"apto para uso {usage} y dentro del presupuesto diario indicado."
            ),
        }
        for vehicle in matches
    ]

    return jsonify(
        {
            "mode": "local_rules",
            "minimum_model_year": MINIMUM_MODEL_YEAR,
            "recommendations": recommendations,
        }
    )
