from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import db, ParkingLot, Floor, ParkingSpot, BookingStatus, AvailableStatus, UserType
from rolecheck.role_required import role_required
from background_tasks.blocklot import check_and_block_lot

class BlockLot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON body"}, 400

        lot_id = data.get('lot_id')

        if not lot_id or lot_id <= 0:
            return {"message": "Invalid lot_id"}, 400

        try:

            lot = ParkingLot.query.filter_by(id=lot_id).with_for_update().first()

            if not lot:
                return {"message": "Parking lot not found"}, 404

            if lot.user_id != user_id:
                return {"message": "Unauthorized"}, 403

            if lot.available == AvailableStatus.BLOCK:
                return {"message": "Lot already blocked"}, 400

            if lot.available == AvailableStatus.PENDING:
                return {"message": "Lot blocking is already pending"}, 400

            if lot.available == AvailableStatus.DELETE:
                return {"message": "Lot already deleted"}, 400

            occupied_spot = db.session.query(ParkingSpot).join(
                Floor, ParkingSpot.floor_id == Floor.id
            ).filter(
                Floor.parking_lot_id == lot_id,
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
            ).with_for_update().limit(1).first()

            if not occupied_spot:

                lot.available = AvailableStatus.BLOCK
                status = "Blocked"

            else:

                lot.available = AvailableStatus.PENDING
                check_and_block_lot.delay(lot.id)
                status = "Pending"

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return {"message": f"error : {str(e)}"}, 500

        return {
            "status": status,
            "message": "Block lot request processed"
        }, 200