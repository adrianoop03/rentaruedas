import json
import sqlite3

from flask import current_app, g


DEMO_VEHICLES = [
    {
        "brand": "Fiat",
        "model": "Cronos",
        "year": 2024,
        "category": "auto",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 55000,
    },
    {
        "brand": "Toyota",
        "model": "Yaris",
        "year": 2024,
        "category": "auto",
        "passengers": 5,
        "uses": ["ciudad", "familiar"],
        "daily_rate_ars": 70000,
    },
    {
        "brand": "Peugeot",
        "model": "208",
        "year": 2024,
        "category": "auto",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 65000,
    },
    {
        "brand": "Chevrolet",
        "model": "Tracker",
        "year": 2024,
        "category": "camioneta",
        "passengers": 5,
        "uses": ["familiar", "mixto"],
        "daily_rate_ars": 105000,
    },
    {
        "brand": "Ford",
        "model": "Ranger",
        "year": 2024,
        "category": "camioneta",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 140000,
    },
    {
        "brand": "Nissan",
        "model": "Frontier",
        "year": 2024,
        "category": "camioneta",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 135000,
    },
    {
        "brand": "Fiat",
        "model": "Fiorino",
        "year": 2024,
        "category": "utilitario",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 90000,
    },
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def init_db():
    database = get_db()
    database.execute(
        """
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            category TEXT NOT NULL CHECK(category IN ('auto', 'camioneta', 'utilitario')),
            passengers INTEGER NOT NULL CHECK(passengers > 0),
            uses TEXT NOT NULL,
            daily_rate_ars INTEGER NOT NULL CHECK(daily_rate_ars > 0),
            available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0, 1)),
            is_demo INTEGER NOT NULL DEFAULT 1 CHECK(is_demo IN (0, 1))
        )
        """
    )
    vehicle_count = database.execute(
        "SELECT COUNT(*) AS count FROM vehicles"
    ).fetchone()["count"]
    if vehicle_count == 0 and current_app.config["SEED_DEMO_DATA"]:
        database.executemany(
            """
            INSERT INTO vehicles (
                brand, model, year, category, passengers, uses,
                daily_rate_ars, available, is_demo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, 1)
            """,
            [
                (
                    vehicle["brand"],
                    vehicle["model"],
                    vehicle["year"],
                    vehicle["category"],
                    vehicle["passengers"],
                    json.dumps(vehicle["uses"], ensure_ascii=False),
                    vehicle["daily_rate_ars"],
                )
                for vehicle in DEMO_VEHICLES
            ],
        )
    database.commit()
