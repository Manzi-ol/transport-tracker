# Transit Board

> Project #70 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small intercity bus tracker: vehicles, routes, scheduled trips, seat inventory and passenger bookings.

## Features

- Vehicle and route registry
- Scheduled trips with departure time, fare and seat capacity
- Live seat availability computed from bookings
- Server-side overbooking protection
- Booking confirmation with total fare

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/vehicles/` | List Vehicles |
| GET/POST | `/t/vehicles/new` | Create Vehicle |
| GET/POST | `/t/vehicles/<id>/edit` | Edit Vehicle |
| POST | `/t/vehicles/<id>/delete` | Delete Vehicle |
| GET | `/t/routes/` | List Routes |
| GET/POST | `/t/routes/new` | Create Route |
| GET/POST | `/t/routes/<id>/edit` | Edit Route |
| POST | `/t/routes/<id>/delete` | Delete Route |
| GET | `/t/trips/` | List Trips |
| GET/POST | `/t/trips/new` | Create Trip |
| GET/POST | `/t/trips/<id>/edit` | Edit Trip |
| POST | `/t/trips/<id>/delete` | Delete Trip |
| GET | `/t/bookings/` | List Bookings |
| GET/POST | `/t/bookings/new` | Create Booking |
| GET/POST | `/t/bookings/<id>/edit` | Edit Booking |
| POST | `/t/bookings/<id>/delete` | Delete Booking |
| GET | `/departures` | Trip board |
| POST | `/trips/<id>/book` | Book seats |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

A trip stores its capacity; bookings store seats. Availability is `capacity - SUM(seats)` for that trip, calculated on each request, so two bookings cannot silently oversell a seat.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/transport-tracker)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t transport-tracker .
docker run -p 8000:8000 -e PORT=8000 transport-tracker
```
