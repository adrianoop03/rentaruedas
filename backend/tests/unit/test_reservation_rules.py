import unittest
from datetime import datetime, timezone

from app.services.reservation_service import parse_datetime, rental_days
from app.services.reservation_service import ReservationError


class ReservationRuleTests(unittest.TestCase):
    def test_rental_days_count_pickup_and_return_calendar_dates(self):
        pickup = datetime(2026, 12, 14, 14, tzinfo=timezone.utc)
        returned = datetime(2026, 12, 15, 13, tzinfo=timezone.utc)

        self.assertEqual(rental_days(pickup, returned), 2)

    def test_rental_days_same_date_has_one_day_minimum(self):
        pickup = datetime(2026, 12, 14, 10, tzinfo=timezone.utc)
        returned = datetime(2026, 12, 14, 18, tzinfo=timezone.utc)

        self.assertEqual(rental_days(pickup, returned), 1)

    def test_datetime_requires_timezone(self):
        with self.assertRaises(ReservationError):
            parse_datetime("2026-12-14T10:00", "pickup_at")

    def test_datetime_normalizes_to_utc(self):
        parsed = parse_datetime("2026-12-14T10:00:00-03:00", "pickup_at")

        self.assertEqual(parsed, datetime(2026, 12, 14, 13, tzinfo=timezone.utc))


if __name__ == "__main__":
    unittest.main()
