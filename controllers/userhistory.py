from flask import Blueprint, render_template, session
from models import ParkingBookingArchive

user_history_bp = Blueprint('history', __name__)

@user_history_bp.route('/userdashboard/history')
def history():
    arcbookings = []

    user_id = session.get('user_id')
    
    rows = ParkingBookingArchive.query.filter_by(user_id = user_id).order_by(ParkingBookingArchive.parking_timestamp).all()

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

        arcbookings.append(record_dict)

    return render_template('history/history.html', spot_data=arcbookings)