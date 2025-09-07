from flask import Blueprint, render_template, request, session, flash, redirect, url_for
from models import db, ReserveParkingSpot, ParkingBookingArchive, ParkingSpot
from datetime import datetime

release_spot_bp = Blueprint('release', __name__)

@release_spot_bp.route('/userdashboard/releasespot', methods=['GET', 'POST'])
def releasespot():
    user_id = session.get('user_id')
    
    if request.method == 'POST':
        spot_id = request.form['spot_id']
        lot_id = request.form['lot_id']

        reservation = ReserveParkingSpot.query.filter_by(user_id = user_id, spot_id = spot_id, lot_id = lot_id).first()

        if reservation:
            archive = ParkingBookingArchive(
                spot_id=reservation.spot_id,
                user_id=reservation.user_id,
                lot_id=reservation.lot_id,
                parking_timestamp=reservation.parking_timestamp,
                leaving_timestamp=datetime.now(),
                parking_cost_per_unit_time=reservation.parking_cost_per_unit_time
            )
            db.session.add(archive)

            spot = ParkingSpot.query.filter_by(id=spot_id).first()
            if spot:
                spot.status = 'A'

            db.session.delete(reservation)

            db.session.commit()

            flash("Parking spot released successfully.", "success")
            return redirect(url_for('release.releasespot'))

    reservation = ReserveParkingSpot.query.filter_by(user_id = user_id).all() 

    return render_template('release/releasespot.html', spot_data=reservation)
