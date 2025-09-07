from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, ParkingLot, ParkingSpot, ReserveParkingSpot

spot_booking_bp = Blueprint('spot_booking', __name__)

@spot_booking_bp.route('/userdashboard/viewlots', methods=["GET", "POST"])
def viewlots():

    if request.method == "POST":
        spot_id = request.form['spot_id']
        lot_id = request.form['lot_id']
        user_id = session.get('user_id')

        lot = ParkingLot.query.filter_by(id = lot_id).first()
        price = lot.price

        spot = ParkingSpot.query.filter_by(spot_id=spot_id, parking_lot_id=lot_id).first()
        spot.status = 'O'

        reservation = ReserveParkingSpot(
            spot_id=spot_id,
            user_id=user_id,
            lot_id=lot_id,
            parking_cost_per_unit_time=price
        )

        db.session.add(reservation)
        db.session.commit()

        flash("Spot booked successfully!", "success")
        return redirect(url_for('spot_booking.viewlots'))

    lots = ParkingLot.query.all()

    lot_list = []
    for lot in lots:
        lot_dict = {
            'id': lot.id,
            'location_name': lot.location_name,
            'address': lot.address,
            'city': lot.city,
            'state': lot.state,
            'total_no_of_spots': lot.total_no_of_spots,
            'price': lot.price,
            'pincode': lot.pincode,
            'spots': []
        }

        spots = ParkingSpot.query.filter_by(parking_lot_id = lot.id).all()
        for spot in spots:
            lot_dict['spots'].append({
                'spot_id' : spot.spot_id,
                'status' : spot.status
            })

        lot_list.append(lot_dict) 

    return render_template('book/spotbooking.html', lots=lot_list)


