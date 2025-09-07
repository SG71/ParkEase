from flask import Blueprint, render_template
from models import ParkingLot, ParkingSpot

view_lot_bp = Blueprint('view_lots', __name__)

@view_lot_bp.route('/admindashboard/viewlots')
def viewlots():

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

    return render_template('lot_and_spot/viewlots.html', lots=lot_list)

