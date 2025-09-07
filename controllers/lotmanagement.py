from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, ParkingLot, ParkingSpot

lot_bp = Blueprint('lot', __name__)
create_lot_bp = Blueprint('create_lot', __name__)
edit_lot_bp = Blueprint('edit_lot', __name__)
edit_price_bp = Blueprint('edit_price', __name__)
edit_count_bp = Blueprint('edit_count', __name__)
delete_lot_bp = Blueprint('delete_lot', __name__)


@lot_bp.route('/admindashboard/managelots')
def managelots():
    return render_template('lot_management/managelots.html')

@create_lot_bp.route('/admindashboard/managelots/create', methods=['GET', 'POST'])
def createlot():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        pincode = request.form['pincode']
        total_no_of_spots = int(request.form['total_no_of_spots'])
        price = float(request.form['price'])

        existing = ParkingLot.query.filter_by(location_name = location_name, address = address, pincode = pincode).first()

        if existing:
            flash("Lot already exists", "danger")
            return render_template('lot_management/createlots.html')

        lot = ParkingLot(
            location_name = location_name,
            address = address,
            city = city,
            state = state,
            pincode = pincode,
            total_no_of_spots = total_no_of_spots,
            price = price
        )

        db.session.add(lot)
        db.session.commit()
        
        spots = [
            ParkingSpot(parking_lot_id=lot.id, spot_id=i + 1)
            for i in range(total_no_of_spots)
        ]
        db.session.bulk_save_objects(spots)
        db.session.commit()

        flash("Parking lot created successfully!", "success")
        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/createlots.html')

@edit_lot_bp.route('/admindashboard/managelots/edit')
def editlot():
    return render_template('lot_management/updatechoice.html')

@edit_price_bp.route('/admindashboard/managelots/edit/price', methods=['GET', 'POST'])
def editprice():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        new_price = float(request.form['price'])

        lot = ParkingLot.query.filter_by(location_name = location_name, address = address, city = city, state = state).first()

        if not lot:
            flash("Lot not found", "danger")
            return render_template('lot_management/editprice.html')

        lot.price = new_price  
        db.session.commit()  

        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/editprice.html')

@edit_count_bp.route('/admindashboard/managelots/edit/count', methods=['GET', 'POST'])
def editcount():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        new_spots = int(request.form['total_no_of_spots'])

        lot = ParkingLot.query.filter_by(location_name = location_name, address = address, city = city, state = state).first()

        if not lot:
            flash("Lot not found", "danger")
            return render_template('lot_management/editcount.html')

        lot_id = lot.id
        old_spot_count = lot.total_no_of_spots

        lot.total_no_of_spots = new_spots
        db.session.commit()  

        if new_spots > old_spot_count:
            spots = [
            ParkingSpot(parking_lot_id=lot.id, spot_id=old_spot_count + i + 1)
            for i in range(new_spots - old_spot_count)
            ]
            db.session.bulk_save_objects(spots)
            db.session.commit()

        elif new_spots < old_spot_count:
            spots_to_remove = ParkingSpot.query.filter_by(parking_lot_id=lot_id, status='A').order_by(ParkingSpot.id.desc()).limit(old_spot_count - new_spots).all()

            if len(spots_to_remove) < (old_spot_count - new_spots):
                flash("Not enough available spots to reduce count. Reduce bookings first.", "warning")
                return render_template('lot_management/editcount.html')

            for spot in spots_to_remove:
                db.session.delete(spot)

            db.session.commit()
            
        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/editcount.html')

@delete_lot_bp.route('/admindashboard/managelots/delete', methods=['GET', 'POST'])
@edit_price_bp.route('/admindashboard/managelots/delete', methods=['GET', 'POST'])
def deletelot():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()

        lot = ParkingLot.query.filter_by(
            location_name=location_name,
            address=address,
            city=city,
            state=state
        ).first()

        if not lot:
            flash("Lot not found", "danger")
            return render_template('lot_management/deletelots.html')

        lot_id = lot.id

        booked_spots = ParkingSpot.query.filter(
            ParkingSpot.parking_lot_id == lot_id,
            ParkingSpot.status != 'A' 
        ).all()

        if booked_spots:
            flash("Cannot delete lot: one or more spots are currently booked.", "warning")
            return render_template('lot_management/deletelots.html')

        ParkingSpot.query.filter_by(parking_lot_id=lot_id).delete()

        db.session.delete(lot)
        db.session.commit()

        flash("Parking lot and all associated spots deleted successfully.", "success")
        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/deletelots.html')
