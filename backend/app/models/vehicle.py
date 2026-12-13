import json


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
