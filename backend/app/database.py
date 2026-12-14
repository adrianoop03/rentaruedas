import json
import sqlite3

from flask import current_app, g


DEMO_VEHICLES = [
    {
        "brand": "Fiat",
        "model": "Cronos",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 55000,
    },
    {
        "brand": "Toyota",
        "model": "Yaris",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar"],
        "daily_rate_ars": 70000,
    },
    {
        "brand": "Peugeot",
        "model": "208",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 65000,
    },
    {
        "brand": "Chevrolet",
        "model": "Tracker",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["familiar", "mixto"],
        "daily_rate_ars": 105000,
    },
    {
        "brand": "Ford",
        "model": "Ranger",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 140000,
    },
    {
        "brand": "Nissan",
        "model": "Frontier",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 135000,
    },
    {
        "brand": "Fiat",
        "model": "Fiorino",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 90000,
    },
    {
        "brand": "Chevrolet",
        "model": "Onix",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 102000,
    },
    {
        "brand": "Chevrolet",
        "model": "S10",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 180000,
    },
    {
        "brand": "Citroen",
        "model": "Berlingo",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "diesel",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 135000,
    },
    {
        "brand": "Citroen",
        "model": "C4 Cactus",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 115000,
    },
    {
        "brand": "Fiat",
        "model": "Strada",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 130000,
    },
    {
        "brand": "Fiat",
        "model": "Titano",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 190000,
    },
    {
        "brand": "Hyundai",
        "model": "HB20",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 108000,
    },
    {
        "brand": "Iveco",
        "model": "Daily",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "diesel",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 220000,
    },
    {
        "brand": "Jeep",
        "model": "Renegade",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 130000,
    },
    {
        "brand": "Mercedes",
        "model": "Sprinter",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "diesel",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 230000,
    },
    {
        "brand": "Nissan",
        "model": "Kicks",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 125000,
    },
    {
        "brand": "Peugeot",
        "model": "Landtrek",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 180000,
    },
    {
        "brand": "Peugeot",
        "model": "Partner",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 125000,
    },
    {
        "brand": "Peugeot",
        "model": "Partner 2",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 130000,
    },
    {
        "brand": "RAM",
        "model": "1500",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 260000,
    },
    {
        "brand": "Renault",
        "model": "Alaskan",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 180000,
    },
    {
        "brand": "Renault",
        "model": "Kangoo",
        "year": 2024,
        "category": "utilitario",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 2,
        "uses": ["trabajo", "carga"],
        "daily_rate_ars": 130000,
    },
    {
        "brand": "Renault",
        "model": "Sandero",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 105000,
    },
    {
        "brand": "Toyota",
        "model": "Corolla",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 140000,
    },
    {
        "brand": "Toyota",
        "model": "Corolla Cross",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 160000,
    },
    {
        "brand": "Toyota",
        "model": "Hilux",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 185000,
    },
    {
        "brand": "Toyota",
        "model": "Hilux 2",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 190000,
    },
    {
        "brand": "Volkswagen",
        "model": "Amarok",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 200000,
    },
    {
        "brand": "Volkswagen",
        "model": "Amarok 2",
        "year": 2024,
        "category": "camioneta",
        "fuel_type": "diesel",
        "transmission": "manual",
        "passengers": 5,
        "uses": ["trabajo", "carga", "mixto"],
        "daily_rate_ars": 205000,
    },
    {
        "brand": "Volkswagen",
        "model": "T-Cross",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 145000,
    },
    {
        "brand": "Volkswagen",
        "model": "Virtus",
        "year": 2024,
        "category": "auto",
        "fuel_type": "nafta",
        "transmission": "automatic",
        "passengers": 5,
        "uses": ["ciudad", "familiar", "mixto"],
        "daily_rate_ars": 125000,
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
            fuel_type TEXT NOT NULL DEFAULT 'nafta' CHECK(fuel_type IN ('nafta', 'diesel')),
            transmission TEXT NOT NULL DEFAULT 'manual'
                CHECK(transmission IN ('automatic', 'manual')),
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
    fuel_type_added = _add_column_if_missing(
        database,
        "vehicles",
        "fuel_type",
        "TEXT NOT NULL DEFAULT 'nafta' CHECK(fuel_type IN ('nafta', 'diesel'))",
    )
    transmission_added = _add_column_if_missing(
        database,
        "vehicles",
        "transmission",
        "TEXT NOT NULL DEFAULT 'manual' CHECK(transmission IN ('automatic', 'manual'))",
    )
    if status_added:
        database.execute(
            """
            UPDATE vehicles
            SET status = CASE WHEN available = 1 THEN 'available' ELSE 'out_of_service' END
            """
        )
    if fuel_type_added:
        database.execute(
            """
            UPDATE vehicles
            SET fuel_type = 'diesel'
            WHERE (brand = 'Ford' AND model = 'Ranger')
               OR (brand = 'Nissan' AND model = 'Frontier')
            """
        )
    if transmission_added:
        for vehicle in DEMO_VEHICLES:
            database.execute(
                """
                UPDATE vehicles
                SET category = ?, fuel_type = ?, transmission = ?
                WHERE brand = ? AND model = ? AND is_demo = 1
                """,
                (
                    vehicle["category"],
                    vehicle["fuel_type"],
                    vehicle["transmission"],
                    vehicle["brand"],
                    vehicle["model"],
                ),
            )
    database.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('client', 'admin')),
            driver_license_storage_name TEXT,
            driver_license_filename TEXT,
            driver_license_uploaded_at TEXT,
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
            pickup_acknowledged_at TEXT,
            pickup_acknowledged_by TEXT,
            return_at TEXT,
            return_condition TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contract_id INTEGER NOT NULL REFERENCES contracts(id),
            amount_ars INTEGER NOT NULL CHECK(amount_ars > 0),
            method TEXT NOT NULL,
            provider_payment_id TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS payment_attempts (
            external_reference TEXT PRIMARY KEY,
            contract_id INTEGER NOT NULL REFERENCES contracts(id),
            user_id INTEGER NOT NULL REFERENCES users(id),
            amount_ars INTEGER NOT NULL CHECK(amount_ars > 0),
            preference_id TEXT NOT NULL,
            checkout_url TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            provider_payment_id TEXT,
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
    _add_column_if_missing(database, "users", "driver_license_storage_name", "TEXT")
    _add_column_if_missing(database, "users", "driver_license_filename", "TEXT")
    _add_column_if_missing(database, "users", "driver_license_uploaded_at", "TEXT")
    _add_column_if_missing(
        database,
        "contracts",
        "pickup_acknowledged_at",
        "TEXT",
    )
    _add_column_if_missing(
        database,
        "contracts",
        "pickup_acknowledged_by",
        "TEXT",
    )
    _add_column_if_missing(
        database,
        "payments",
        "provider_payment_id",
        "TEXT",
    )
    database.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_provider_payment
        ON payments(provider_payment_id) WHERE provider_payment_id IS NOT NULL
        """
    )
    if current_app.config["SEED_DEMO_DATA"]:
        existing_vehicles = {
            (row["brand"].casefold(), row["model"].casefold())
            for row in database.execute("SELECT brand, model FROM vehicles")
        }
        for vehicle in DEMO_VEHICLES:
            key = (vehicle["brand"].casefold(), vehicle["model"].casefold())
            if key in existing_vehicles:
                continue
            database.execute(
                """
                INSERT INTO vehicles (
                    brand, model, year, category, fuel_type, transmission,
                    passengers, uses, daily_rate_ars, available, is_demo
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1)
                """,
                (
                    vehicle["brand"],
                    vehicle["model"],
                    vehicle["year"],
                    vehicle["category"],
                    vehicle["fuel_type"],
                    vehicle["transmission"],
                    vehicle["passengers"],
                    json.dumps(vehicle["uses"], ensure_ascii=False),
                    vehicle["daily_rate_ars"],
                ),
            )
            existing_vehicles.add(key)
    database.commit()
