import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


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


if __name__ == "__main__":
    unittest.main()
