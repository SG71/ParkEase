from flask import Blueprint, render_template
from models import ReserveParkingSpot, ParkingBookingArchive
from collections import defaultdict

archived_parking_record_bp = Blueprint('archivedparkingrecord', __name__)
active_parking_record_bp = Blueprint('activeparkingrecord', __name__)

@archived_parking_record_bp.route('/admindashboard/archivedrecorddetails')
def archiverecorddetails():
    rows = ParkingBookingArchive.query.order_by(ParkingBookingArchive.parking_timestamp).all()

    bookings = defaultdict(list)
    for row in rows:
        entry = row.parking_timestamp
        exit = row.leaving_timestamp
        duration = round((exit - entry).total_seconds() / 3600, 2)
        date = entry.date().isoformat()
        cost = round(duration * row.parking_cost_per_unit_time, 2)

        record_dict = {
            'id': row.id,
            'spot_id': row.spot_id,
            'user_id': row.user_id,
            'lot_id': row.lot_id,
            'parking_timestamp': entry.strftime("%Y-%m-%d %H:%M:%S"),
            'leaving_timestamp': exit.strftime("%Y-%m-%d %H:%M:%S"),
            'parking_cost_per_unit_time': row.parking_cost_per_unit_time,
            'duration_hours': duration,
            'cost': cost
        }

        bookings[date].append(record_dict)

    return render_template('record/archivedparkingrecord.html', booking_data=bookings)


@active_parking_record_bp.route('/admindashboard/activerecorddetails')
def activerecorddetails():
    rows = ReserveParkingSpot.query.order_by(ReserveParkingSpot.parking_timestamp).all()

    bookings = defaultdict(list)
    for row in rows:
        entry = row.parking_timestamp
        date = entry.date().isoformat()

        record_dict = {
            'id': row.id,
            'spot_id': row.spot_id,
            'user_id': row.user_id,
            'lot_id': row.lot_id,
            'parking_timestamp': entry.strftime("%Y-%m-%d %H:%M:%S"),
            'parking_cost_per_unit_time': row.parking_cost_per_unit_time
        }

        bookings[date].append(record_dict)

    return render_template('record/activeparkingrecord.html', booking_data=bookings)
