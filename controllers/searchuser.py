from flask import Blueprint, render_template, request, flash
from models import User, ReserveParkingSpot, ParkingBookingArchive

search_user_bp = Blueprint('search', __name__)

@search_user_bp.route('/search', methods=['GET', 'POST'])  
def searchuser():
    user = None
    arcbookings = []
    actbookings = []

    if request.method == 'POST':
        user_id = request.form['user_id'].strip()

        if not user_id.isdigit():
            flash("User ID must be numeric", "warning")
            return render_template('dashboard/admindashboard.html', user=None)

        user = User.query.filter_by(id=int(user_id)).first()

        if not user:
            flash("No user found with that ID", "danger")
            return render_template('dashboard/admindashboard.html')
        
        arcrows = ParkingBookingArchive.query.filter_by(user_id=user_id).order_by(ParkingBookingArchive.parking_timestamp).all()

        for row in arcrows:
            entry = row.parking_timestamp
            exit = row.leaving_timestamp
            duration = round((exit - entry).total_seconds() / 3600, 2)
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

        actrows = ReserveParkingSpot.query.filter_by(user_id=user_id).order_by(ReserveParkingSpot.parking_timestamp).all()

        for row in actrows:
            entry = row.parking_timestamp

            record_dict = {
                'id': row.id,
                'spot_id': row.spot_id,
                'user_id': row.user_id,
                'lot_id': row.lot_id,
                'parking_timestamp': entry.strftime("%Y-%m-%d %H:%M:%S"),
                'parking_cost_per_unit_time': row.parking_cost_per_unit_time
            }

            actbookings.append(record_dict)

    return render_template('search/searchuser.html', user=user, arcbookings=arcbookings, actbookings=actbookings)

