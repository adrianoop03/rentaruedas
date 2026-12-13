import json

from ..db import get_db
from ..models.vehicle import vehicle_to_dict


MINIMUM_MODEL_YEAR = 2024


def get_recommendations(passengers, usage, budget):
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
    matches.sort(
        key=lambda vehicle: (
            vehicle["daily_rate_ars"],
            vehicle["brand"],
            vehicle["model"],
        )
    )

    return [
        {
            **vehicle,
            "explanation": (
                f"Modelo {vehicle['year']}, disponible para {passengers} o mas personas; "
                f"apto para uso {usage} y dentro del presupuesto diario indicado."
            ),
        }
        for vehicle in matches
    ]
