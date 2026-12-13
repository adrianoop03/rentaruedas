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
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def _add_column_if_missing(database, table, column, definition):
    existing_columns = {
        row["name"] for row in database.execute(f"PRAGMA table_info({table})")
    }
    if column not in existing_columns:
        database.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
        return True
    return False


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
            is_demo INTEGER NOT NULL DEFAULT 1 CHECK(is_demo IN (0, 1)),
            status TEXT NOT NULL DEFAULT 'available'
                CHECK(status IN ('available', 'out_of_service')),
            active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1))
        )
        """
    )
    status_added = _add_column_if_missing(
        database,
        "vehicles",
        "status",
        "TEXT NOT NULL DEFAULT 'available'",
    )
    _add_column_if_missing(
        database,
        "vehicles",
        "active",
        "INTEGER NOT NULL DEFAULT 1",
    )
    if status_added:
        database.execute(
            """
            UPDATE vehicles
            SET status = CASE WHEN available = 1 THEN 'available' ELSE 'out_of_service' END
            """
        )
    database.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('client', 'admin')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
            pickup_at TEXT NOT NULL,
            return_at TEXT NOT NULL,
            daily_rate_ars INTEGER NOT NULL CHECK(daily_rate_ars > 0),
            status TEXT NOT NULL DEFAULT 'confirmed'
                CHECK(status IN ('confirmed', 'cancelled', 'completed')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER NOT NULL UNIQUE REFERENCES reservations(id),
            total_ars INTEGER NOT NULL CHECK(total_ars > 0),
            status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open', 'closed')),
            return_at TEXT,
            return_condition TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contract_id INTEGER NOT NULL REFERENCES contracts(id),
            amount_ars INTEGER NOT NULL CHECK(amount_ars > 0),
            method TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_reservations_vehicle_period
            ON reservations(vehicle_id, pickup_at, return_at, status);
        CREATE INDEX IF NOT EXISTS idx_reservations_user
            ON reservations(user_id, created_at);
        CREATE INDEX IF NOT EXISTS idx_payments_contract
            ON payments(contract_id);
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
