import json
from datetime import datetime, timedelta, timezone

from ..database import get_db
from ..models.vehicle import vehicle_to_dict
from .reservation_service import has_vehicle_conflict


MINIMUM_MODEL_YEAR = 2024


def get_recommendations(passengers, usage, budget, pickup_at=None, return_at=None):
    if pickup_at is None:
        pickup_at = datetime.now(timezone.utc)
        return_at = pickup_at + timedelta(seconds=1)

    candidates = get_db().execute(
        """
        SELECT * FROM vehicles
        WHERE available = 1
          AND active = 1
          AND status = 'available'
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
        and not has_vehicle_conflict(vehicle["id"], pickup_at, return_at)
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
                + " Disponible en el horario consultado."
            ),
        }
        for vehicle in matches
    ]
