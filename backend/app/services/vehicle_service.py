import json

from ..models.vehicle_repository import (
    create_vehicle,
    deactivate_vehicle,
    get_vehicle,
    has_active_reservations,
    list_vehicles,
    update_vehicle,
)


CATEGORIES = {"auto", "camioneta", "utilitario"}
USES = {"ciudad", "familiar", "trabajo", "carga", "mixto"}
STATUSES = {"available", "out_of_service"}


class VehicleError(ValueError):
    pass


def validate_vehicle_data(data, partial=False):
    if not isinstance(data, dict):
        raise VehicleError("Se esperaba un objeto JSON.")
    required_fields = {
        "brand",
        "model",
        "year",
        "category",
        "fuel_type",
        "transmission",
        "passengers",
        "uses",
        "daily_rate_ars",
    }
    if not partial and not required_fields.issubset(data):
        raise VehicleError("Completa todos los datos obligatorios del vehiculo.")

    existing = {}
    if partial:
        for field in required_fields:
            if field in data:
                existing[field] = data[field]
            else:
                existing[field] = None

    brand = data.get("brand", existing.get("brand"))
    model = data.get("model", existing.get("model"))
    year = data.get("year", existing.get("year"))
    category = data.get("category", existing.get("category"))
    fuel_type = data.get("fuel_type", existing.get("fuel_type"))
    transmission = data.get("transmission", existing.get("transmission"))
    passengers = data.get("passengers", existing.get("passengers"))
    uses = data.get("uses", existing.get("uses"))
    rate = data.get("daily_rate_ars", existing.get("daily_rate_ars"))

    if not isinstance(brand, str) or not brand.strip():
        raise VehicleError("La marca es obligatoria.")
    if not isinstance(model, str) or not model.strip():
        raise VehicleError("El modelo es obligatorio.")
    if isinstance(year, bool) or not isinstance(year, int) or year < 2024:
        raise VehicleError("El ano modelo debe ser 2024 o posterior.")
    if category not in CATEGORIES:
        raise VehicleError("La categoria debe ser auto, camioneta o utilitario.")
    if fuel_type not in {"nafta", "diesel"}:
        raise VehicleError("El combustible debe ser nafta o diesel.")
    if transmission not in {"automatic", "manual"}:
        raise VehicleError("La caja debe ser automática o manual.")
    if isinstance(passengers, bool) or not isinstance(passengers, int) or passengers < 1:
        raise VehicleError("La capacidad debe ser un entero positivo.")
    if (
        not isinstance(uses, list)
        or not uses
        or any(not isinstance(use, str) or use not in USES for use in uses)
    ):
        raise VehicleError("Indica al menos un uso valido para el vehiculo.")
    if isinstance(rate, bool) or not isinstance(rate, int) or rate < 1:
        raise VehicleError("La tarifa diaria debe ser un entero positivo.")

    status = data.get("status", "available")
    if status not in STATUSES:
        raise VehicleError("El estado debe ser available o out_of_service.")

    return {
        "brand": brand.strip(),
        "model": model.strip(),
        "year": year,
        "category": category,
        "fuel_type": fuel_type,
        "transmission": transmission,
        "passengers": passengers,
        "uses_json": json.dumps(uses, ensure_ascii=False),
        "daily_rate_ars": rate,
        "status": status,
    }


def get_fleet(include_inactive=False):
    return list_vehicles(include_inactive)


def add_vehicle(data):
    return create_vehicle(validate_vehicle_data(data))


def edit_vehicle(vehicle_id, data):
    vehicle = get_vehicle(vehicle_id)
    if not vehicle:
        raise VehicleError("No se encontro el vehiculo.")
    current = {
        "brand": vehicle["brand"],
        "model": vehicle["model"],
        "year": vehicle["year"],
        "category": vehicle["category"],
        "fuel_type": vehicle["fuel_type"],
        "transmission": vehicle["transmission"],
        "passengers": vehicle["passengers"],
        "uses": json.loads(vehicle["uses"]),
        "daily_rate_ars": vehicle["daily_rate_ars"],
        "status": vehicle["status"],
    }
    current.update(data)
    validated = validate_vehicle_data(current)
    if validated["status"] == "out_of_service" and has_active_reservations(vehicle_id):
        raise VehicleError(
            "No se puede dejar fuera de servicio un vehiculo con reservas confirmadas."
        )
    return update_vehicle(vehicle_id, validated)


def remove_vehicle(vehicle_id):
    if not get_vehicle(vehicle_id):
        raise VehicleError("No se encontro el vehiculo.")
    if has_active_reservations(vehicle_id):
        raise VehicleError(
            "No se puede dar de baja un vehiculo con reservas confirmadas."
        )
    deactivate_vehicle(vehicle_id)
