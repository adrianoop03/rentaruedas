import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import create_app
from app.database import DEMO_VEHICLES, init_db
from app.models.user import create_user
from werkzeug.security import generate_password_hash


class RecommendationApiTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temporary_directory.name) / "test.sqlite3"
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(database_path),
                "SEED_DEMO_DATA": True,
            }
        )
        self.client = self.app.test_client()
        self.database_path = database_path
        with self.app.app_context():
            self.admin = create_user(
                "Admin de Prueba",
                "admin@example.com",
                generate_password_hash("admin-password"),
                role="admin",
            )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def insert_vehicle(self, brand, year, available=1):
        database = sqlite3.connect(self.database_path)
        try:
            database.execute(
                """
                INSERT INTO vehicles (
                    brand, model, year, category, passengers, uses,
                    daily_rate_ars, available, is_demo
                ) VALUES (?, 'Prueba', ?, 'auto', 5, ?, 50000, ?, 1)
                """,
                (brand, year, json.dumps(["ciudad", "familiar"]), available),
            )
            database.commit()
        finally:
            database.close()

    def register_client(self, email="client@example.com"):
        response = self.client.post(
            "/api/register",
            json={
                "full_name": "Cliente de Prueba",
                "email": email,
                "password": "client-password",
            },
        )
        self.assertEqual(response.status_code, 201)
        return response.json["user"], response.json["access_token"]

    def admin_headers(self):
        response = self.client.post(
            "/api/login",
            json={"email": "admin@example.com", "password": "admin-password"},
        )
        self.assertEqual(response.status_code, 200)
        return {"Authorization": f"Bearer {response.json['access_token']}"}

    @staticmethod
    def future_time(days, hour=12):
        value = datetime.now(timezone.utc) + timedelta(days=days)
        return value.replace(hour=hour, minute=0, second=0, microsecond=0)

    def make_reservation(self, token, pickup, returned, vehicle_id=1):
        return self.client.post(
            "/api/reservations",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "vehicle_id": vehicle_id,
                "pickup_at": pickup.isoformat(),
                "return_at": returned.isoformat(),
            },
        )

    def test_health_endpoint_returns_ok(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})

    def test_vehicle_catalog_marks_seed_data_as_demo(self):
        response = self.client.get("/api/vehicles")
        vehicles = response.json["vehicles"]

        self.assertEqual(response.status_code, 200)
        self.assertTrue(vehicles)
        self.assertTrue(all(vehicle["year"] >= 2024 for vehicle in vehicles))
        self.assertTrue(all(vehicle["is_demo"] for vehicle in vehicles))
        self.assertIn("Cronos", {vehicle["model"] for vehicle in vehicles})
        self.assertEqual(len(vehicles), len(DEMO_VEHICLES))
        self.assertTrue(
            {
                ("Toyota", "Hilux"),
                ("Volkswagen", "Polo"),
                ("Renault", "Duster"),
                ("Chevrolet", "Onix"),
                ("Jeep", "Renegade"),
            }.issubset(
                {(vehicle["brand"], vehicle["model"]) for vehicle in vehicles}
            )
        )

        with self.app.app_context():
            init_db()
        repeated_seed = self.client.get("/api/vehicles")
        self.assertEqual(len(repeated_seed.json["vehicles"]), len(DEMO_VEHICLES))

    def test_demo_seed_adds_missing_models_without_overwriting_existing_vehicles(self):
        database_path = Path(self.temporary_directory.name) / "existing.sqlite3"
        app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(database_path),
                "SEED_DEMO_DATA": False,
            }
        )
        database = sqlite3.connect(database_path)
        try:
            database.execute(
                """
                INSERT INTO vehicles (
                    brand, model, year, category, passengers, uses,
                    daily_rate_ars, available, is_demo
                ) VALUES ('fiat', 'cronos', 2024, 'auto', 5, '[]', 777777, 0, 0)
                """
            )
            database.commit()
        finally:
            database.close()

        app.config["SEED_DEMO_DATA"] = True
        with app.app_context():
            init_db()

        database = sqlite3.connect(database_path)
        try:
            vehicles = database.execute(
                "SELECT brand, model, daily_rate_ars, available, is_demo FROM vehicles"
            ).fetchall()
        finally:
            database.close()

        self.assertEqual(len(vehicles), len(DEMO_VEHICLES))
        existing_cronos = next(
            vehicle
            for vehicle in vehicles
            if vehicle[0].casefold() == "fiat" and vehicle[1].casefold() == "cronos"
        )
        self.assertEqual(existing_cronos, ("fiat", "cronos", 777777, 0, 0))

    def test_recommendations_match_budget_use_capacity_and_year(self):
        response = self.client.post(
            "/api/recommendations",
            json={
                "passengers": 4,
                "usage": "ciudad",
                "budget_ars_per_day": 80000,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "local_rules")
        recommendations = response.json["recommendations"]
        self.assertEqual(
            [vehicle["model"] for vehicle in recommendations],
            ["Cronos", "208", "Yaris"],
        )
        for vehicle in recommendations:
            self.assertGreaterEqual(vehicle["year"], 2024)
            self.assertGreaterEqual(vehicle["passengers"], 4)
            self.assertLessEqual(vehicle["daily_rate_ars"], 80000)
            self.assertIn("ciudad", vehicle["uses"])
            self.assertTrue(vehicle["explanation"])

    def test_recommendations_include_new_demo_models_for_cargo(self):
        response = self.client.post(
            "/api/recommendations",
            json={
                "passengers": 5,
                "usage": "carga",
                "budget_ars_per_day": 200000,
            },
        )

        self.assertEqual(response.status_code, 200)
        models = {vehicle["model"] for vehicle in response.json["recommendations"]}
        self.assertIn("Hilux", models)
        self.assertIn("Strada", models)
        self.assertIn("Kangoo", models)

    def test_recommendations_exclude_old_and_unavailable_vehicles(self):
        self.insert_vehicle("ModeloAntiguo", 2023)
        self.insert_vehicle("NoDisponible", 2024, available=0)

        response = self.client.post(
            "/api/recommendations",
            json={
                "passengers": 2,
                "usage": "ciudad",
                "budget_ars_per_day": 200000,
            },
        )

        brands = {vehicle["brand"] for vehicle in response.json["recommendations"]}
        self.assertNotIn("ModeloAntiguo", brands)
        self.assertNotIn("NoDisponible", brands)

    def test_recommendations_return_empty_list_when_nothing_matches(self):
        response = self.client.post(
            "/api/recommendations",
            json={
                "passengers": 20,
                "usage": "ciudad",
                "budget_ars_per_day": 200000,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["recommendations"], [])

    def test_recommendations_validate_required_fields(self):
        invalid_requests = [
            {"passengers": 0, "usage": "ciudad", "budget_ars_per_day": 50000},
            {"passengers": True, "usage": "ciudad", "budget_ars_per_day": 50000},
            {"passengers": 2, "usage": [], "budget_ars_per_day": 50000},
            {"passengers": 2, "usage": "desconocido", "budget_ars_per_day": 50000},
            {"passengers": 2, "usage": "ciudad", "budget_ars_per_day": float("inf")},
            {"passengers": 2, "usage": "ciudad", "budget_ars_per_day": 0},
        ]

        for payload in invalid_requests:
            with self.subTest(payload=payload):
                response = self.client.post("/api/recommendations", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json)

    def test_recommendations_require_json(self):
        response = self.client.post(
            "/api/recommendations",
            data="not json",
            content_type="text/plain",
        )

        self.assertEqual(response.status_code, 415)
        self.assertIn("error", response.json)

    def test_registration_and_login_keep_role_on_server(self):
        user, token = self.register_client()

        self.assertEqual(user["role"], "client")
        self.assertTrue(token)
        response = self.client.post(
            "/api/login",
            json={"email": "client@example.com", "password": "wrong-password"},
        )
        self.assertEqual(response.status_code, 401)

        with self.app.app_context():
            row = self.app.config["DATABASE"]
            database = sqlite3.connect(row)
            try:
                password_hash = database.execute(
                    "SELECT password_hash FROM users WHERE email = ?",
                    ("client@example.com",),
                ).fetchone()[0]
            finally:
                database.close()
        self.assertNotEqual(password_hash, "client-password")

    def test_admin_can_manage_fleet_and_client_cannot(self):
        _, client_token = self.register_client()
        client_headers = {"Authorization": f"Bearer {client_token}"}
        payload = {
            "brand": "Toyota",
            "model": "Corolla Cross",
            "year": 2025,
            "category": "camioneta",
            "passengers": 5,
            "uses": ["familiar"],
            "daily_rate_ars": 125000,
        }

        denied = self.client.post(
            "/api/vehicles",
            headers=client_headers,
            json=payload,
        )
        self.assertEqual(denied.status_code, 403)

        headers = self.admin_headers()
        created = self.client.post("/api/vehicles", headers=headers, json=payload)
        self.assertEqual(created.status_code, 201)
        vehicle_id = created.json["vehicle"]["id"]
        self.assertTrue(created.json["vehicle"]["is_demo"])

        updated = self.client.patch(
            f"/api/vehicles/{vehicle_id}",
            headers=headers,
            json={"status": "out_of_service"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json["vehicle"]["status"], "out_of_service")

        deleted = self.client.delete(
            f"/api/vehicles/{vehicle_id}",
            headers=headers,
        )
        self.assertEqual(deleted.status_code, 204)

    def test_reservations_prevent_overlaps_and_allow_cancelled_slot(self):
        _, token = self.register_client()
        pickup = self.future_time(5)
        returned = pickup + timedelta(days=1)

        created = self.make_reservation(token, pickup, returned)
        self.assertEqual(created.status_code, 201)
        reservation_id = created.json["reservation"]["id"]

        overlapping = self.make_reservation(
            token,
            pickup + timedelta(hours=2),
            returned + timedelta(hours=2),
        )
        self.assertEqual(overlapping.status_code, 400)
        self.assertIn("reservado", overlapping.json["error"])

        headers = self.admin_headers()
        out_of_service = self.client.patch(
            "/api/vehicles/1",
            headers=headers,
            json={"status": "out_of_service"},
        )
        self.assertEqual(out_of_service.status_code, 400)
        self.assertIn("reservas confirmadas", out_of_service.json["error"])

        cancelled = self.client.post(
            f"/api/reservations/{reservation_id}/cancel",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(cancelled.status_code, 200)
        self.assertEqual(cancelled.json["reservation"]["status"], "cancelled")

        replacement = self.make_reservation(token, pickup, returned)
        self.assertEqual(replacement.status_code, 201)

    def test_customer_cannot_cancel_another_customers_reservation(self):
        _, owner_token = self.register_client("owner@example.com")
        _, other_token = self.register_client("other@example.com")
        pickup = self.future_time(5)
        created = self.make_reservation(
            owner_token,
            pickup,
            pickup + timedelta(days=1),
        )

        response = self.client.post(
            f"/api/reservations/{created.json['reservation']['id']}/cancel",
            headers={"Authorization": f"Bearer {other_token}"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("propias", response.json["error"])

    def test_recommendations_respect_selected_reservation_dates(self):
        _, token = self.register_client()
        pickup = self.future_time(5)
        returned = pickup + timedelta(days=1)
        created = self.make_reservation(token, pickup, returned)
        self.assertEqual(created.status_code, 201)

        response = self.client.post(
            "/api/recommendations",
            json={
                "passengers": 4,
                "usage": "ciudad",
                "budget_ars_per_day": 60000,
                "pickup_at": pickup.isoformat(),
                "return_at": returned.isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["recommendations"], [])

    def test_cancellation_requires_twelve_hour_notice(self):
        _, token = self.register_client()
        pickup = datetime.now(timezone.utc) + timedelta(hours=8)
        created = self.make_reservation(token, pickup, pickup + timedelta(days=1))
        self.assertEqual(created.status_code, 201)

        response = self.client.post(
            f"/api/reservations/{created.json['reservation']['id']}/cancel",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("12 horas", response.json["error"])

    def test_contract_uses_inclusive_days_and_accepts_partial_payments(self):
        _, client_token = self.register_client()
        pickup = self.future_time(3)
        returned = pickup + timedelta(days=1)
        reservation = self.make_reservation(client_token, pickup, returned)
        self.assertEqual(reservation.status_code, 201)
        reservation_id = reservation.json["reservation"]["id"]
        headers = self.admin_headers()

        created = self.client.post(
            f"/api/reservations/{reservation_id}/contract",
            headers=headers,
        )
        self.assertEqual(created.status_code, 201)
        contract = created.json["contract"]
        self.assertEqual(contract["total_ars"], 110000)

        cannot_cancel = self.client.post(
            f"/api/reservations/{reservation_id}/cancel",
            headers={"Authorization": f"Bearer {client_token}"},
        )
        self.assertEqual(cannot_cancel.status_code, 400)
        self.assertIn("contrato", cannot_cancel.json["error"])

        first_payment = self.client.post(
            f"/api/contracts/{contract['id']}/payments",
            headers=headers,
            json={"amount_ars": 40000, "method": "transferencia"},
        )
        self.assertEqual(first_payment.status_code, 200)
        self.assertEqual(first_payment.json["contract"]["balance_ars"], 70000)

        overpayment = self.client.post(
            f"/api/contracts/{contract['id']}/payments",
            headers=headers,
            json={"amount_ars": 70001, "method": "efectivo"},
        )
        self.assertEqual(overpayment.status_code, 400)

        future_return = self.client.post(
            f"/api/contracts/{contract['id']}/return",
            headers=headers,
            json={
                "condition": "Sin daños visibles",
                "returned_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            },
        )
        self.assertEqual(future_return.status_code, 400)

        database = sqlite3.connect(self.database_path)
        try:
            past_pickup = datetime.now(timezone.utc) - timedelta(days=2)
            past_return = past_pickup + timedelta(days=1)
            database.execute(
                "UPDATE reservations SET pickup_at = ?, return_at = ? WHERE id = ?",
                (past_pickup.isoformat(), past_return.isoformat(), reservation_id),
            )
            database.commit()
        finally:
            database.close()

        returned_response = self.client.post(
            f"/api/contracts/{contract['id']}/return",
            headers=headers,
            json={"condition": "Sin daños visibles"},
        )
        self.assertEqual(returned_response.status_code, 200)
        self.assertEqual(returned_response.json["contract"]["status"], "closed")
        self.assertEqual(
            returned_response.json["contract"]["return_condition"],
            "Sin daños visibles",
        )


if __name__ == "__main__":
    unittest.main()
