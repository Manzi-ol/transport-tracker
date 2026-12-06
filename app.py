"""Transit Board - Bus trips, seat availability and bookings"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'Transit Board', 'subtitle': 'Bus trips, seat availability and bookings', 'tables': {'vehicles': {'label': 'Vehicles', 'display': 'plate', 'columns': {'plate': {'label': 'Plate', 'type': 'text', 'required': True}, 'kind': {'label': 'Kind', 'type': 'select', 'options': ['bus', 'minibus', 'coaster']}, 'capacity': {'label': 'Capacity', 'type': 'integer', 'required': True}, 'status': {'label': 'Status', 'type': 'select', 'options': ['active', 'maintenance']}}}, 'routes': {'label': 'Routes', 'display': 'name', 'columns': {'name': {'label': 'Route', 'type': 'text', 'required': True}, 'origin': {'label': 'From', 'type': 'text', 'required': True}, 'destination': {'label': 'To', 'type': 'text', 'required': True}, 'distance_km': {'label': 'Distance (km)', 'type': 'integer'}}}, 'trips': {'label': 'Trips', 'columns': {'route_id': {'label': 'Route', 'type': 'relation', 'relation': 'routes', 'display': 'name'}, 'vehicle_id': {'label': 'Vehicle', 'type': 'relation', 'relation': 'vehicles', 'display': 'plate'}, 'depart': {'label': 'Departs', 'type': 'text'}, 'fare': {'label': 'Fare', 'type': 'money', 'required': True}, 'seats': {'label': 'Seats', 'type': 'integer', 'required': True}}}, 'bookings': {'label': 'Bookings', 'display': 'passenger', 'columns': {'trip_id': {'label': 'Trip', 'type': 'relation', 'relation': 'trips', 'display': 'id'}, 'passenger': {'label': 'Passenger', 'type': 'text', 'required': True}, 'seats': {'label': 'Seats', 'type': 'integer', 'required': True}, 'total': {'label': 'Total', 'type': 'money'}, 'created': {'label': 'Booked', 'type': 'date'}}}}, 'stats': [{'label': 'Trips', 'sql': 'SELECT COUNT(*) FROM trips'}, {'label': 'Seats sold', 'sql': 'SELECT COALESCE(SUM(seats),0) FROM bookings'}, {'label': 'Revenue', 'sql': 'SELECT COALESCE(SUM(total),0) FROM bookings', 'money': True}], 'seed': {'vehicles': [{'plate': 'RAB 101A', 'kind': 'bus', 'capacity': 40, 'status': 'active'}, {'plate': 'RAC 202B', 'kind': 'coaster', 'capacity': 28, 'status': 'active'}, {'plate': 'RAD 303C', 'kind': 'minibus', 'capacity': 18, 'status': 'maintenance'}], 'routes': [{'name': 'Kigali - Musanze', 'origin': 'Kigali', 'destination': 'Musanze', 'distance_km': 95}, {'name': 'Kigali - Huye', 'origin': 'Kigali', 'destination': 'Huye', 'distance_km': 135}], 'trips': [{'route_id': 1, 'vehicle_id': 1, 'depart': '07:00', 'fare': 5000, 'seats': 40}, {'route_id': 2, 'vehicle_id': 2, 'depart': '08:30', 'fare': 7000, 'seats': 28}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    def seats_left(trip):
        booked = one("SELECT COALESCE(SUM(seats),0) AS n FROM bookings WHERE trip_id=?", (trip["id"],))["n"]
        return trip["seats"] - booked


    @app.route("/departures")
    def departures():
        items = query("SELECT trips.*, routes.name AS route, routes.origin, routes.destination, vehicles.plate "
                      "FROM trips JOIN routes ON routes.id=trips.route_id JOIN vehicles ON vehicles.id=trips.vehicle_id")
        body = "<div class='grid'>"
        for t in items:
            left = seats_left(t)
            body += ("<div class='card'><h2>%s</h2><p class='muted'>%s to %s - %s</p>"
                     "<p><strong>%s RWF</strong></p><p>%d seats left</p>"
                     "<form method='post' action='/trips/%d/book'><input name='passenger' placeholder='Passenger name' required>"
                     "<input name='seats' type='number' min='1' max='%d' value='1' style='margin-top:8px'>"
                     "<button class='btn' type='submit' style='margin-top:8px'%s>Book</button></form></div>") % (
                kit.esc(t["route"]), kit.esc(t["origin"]), kit.esc(t["destination"]), kit.esc(t["depart"]),
                kit.money(t["fare"]), left, t["id"], max(left, 1), "" if left > 0 else " disabled")
        body += "</div>"
        return page("Departures", body, "Seat availability updates after every booking.")


    @app.route("/trips/<int:tid>/book", methods=["POST"])
    def book(tid):
        trip = get_row("trips", tid)
        if not trip:
            return page("Not found", "<p>Trip not found.</p>"), 404
        passenger = request.form.get("passenger", "").strip()
        try:
            seats = int(request.form.get("seats", "0"))
        except ValueError:
            seats = 0
        left = seats_left(trip)
        if not passenger:
            flash("Passenger name is required.", "error")
        elif seats <= 0 or seats > left:
            flash("Only %d seat(s) left." % left, "error")
        else:
            total = seats * trip["fare"]
            insert("bookings", {"trip_id": tid, "passenger": passenger, "seats": seats,
                                "total": total, "created": kit.today_iso()})
            flash("Booked %d seat(s) for %s RWF." % (seats, kit.money(total)), "success")
        return redirect("/departures")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
