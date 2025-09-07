from flask import Blueprint, render_template, session, redirect, url_for, flash
from models import ReserveParkingSpot

admindashboard_bp = Blueprint('admin' , __name__)
userdashboard_bp = Blueprint('user', __name__)

@admindashboard_bp.route('/admindashboard')
def admindashboard():
    if not session:
        flash("Please login" , "info")
        return redirect(url_for('adminlogin.admin_login'))
    
    return render_template('dashboard/admindashboard.html')

@userdashboard_bp.route('/userdashboard')
def userdashboard():
    if not session:
        flash("Please login", "info")
        return redirect(url_for('userlogin.user_login'))
    
    user_id = session.get('user_id')

    actbookings = []
    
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

    return render_template('dashboard/userdashboard.html', user_id=user_id, spot_data=actbookings)
