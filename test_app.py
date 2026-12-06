import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class TransitTests(AppCase):
    def test_departures_render(self):
        self.assertIn(b"Kigali - Musanze", self.c.get("/departures").data)

    def test_booking_total_and_availability(self):
        self.c.post("/trips/1/book", data={"passenger": "Jean", "seats": "2"})
        html = self.c.get("/departures").data
        self.assertIn(b"38 seats left", html)
        self.assertIn(b"10,000.00", self.c.get("/t/bookings/").data)

    def test_overbooking_rejected(self):
        self.c.post("/trips/1/book", data={"passenger": "Jean", "seats": "99"})
        self.assertIn(b"Only 40 seat", self.c.get("/departures").data)

    def test_passenger_required(self):
        self.c.post("/trips/1/book", data={"passenger": "", "seats": "1"})
        self.assertIn(b"Passenger name is required", self.c.get("/departures").data)

    def test_seat_sold_stat(self):
        self.c.post("/trips/2/book", data={"passenger": "Aline", "seats": "3"})
        self.assertIn(b"3", self.c.get("/").data)
