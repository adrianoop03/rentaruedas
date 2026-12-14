import json


def vehicle_to_dict(vehicle):
    if "display_status" in vehicle.keys():
        status = vehicle["display_status"]
    else:
        status = vehicle["status"] if "status" in vehicle.keys() else (
            "available" if vehicle["available"] else "out_of_service"
        )
    active = bool(vehicle["active"]) if "active" in vehicle.keys() else True
    return {
        "id": vehicle["id"],
        "brand": vehicle["brand"],
        "model": vehicle["model"],
        "year": vehicle["year"],
        "category": vehicle["category"],
        "fuel_type": vehicle["fuel_type"],
        "transmission": vehicle["transmission"],
        "passengers": vehicle["passengers"],
        "uses": json.loads(vehicle["uses"]),
        "daily_rate_ars": vehicle["daily_rate_ars"],
        "available": bool(vehicle["available"]) and status == "available" and active,
        "status": status,
        "active": active,
        "is_demo": bool(vehicle["is_demo"]),
    }
