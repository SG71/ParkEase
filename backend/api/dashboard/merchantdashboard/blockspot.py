from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from models import Floor, ParkingSpot, ParkingLot, AvailableStatus, BookingStatus, UserType, db
from rolecheck.role_required import role_required
from background_tasks.blockspot import check_and_block_spot
from marshmallow import ValidationError
from schemas import AllID
from services.availability_checks import (
    validate_lot_active,
    validate_floor_active,
    validate_spot_blockable
)

class BlockSpot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        schema = AllID()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot_id = data["lot_id"]
        floor_id = data["floor_id"]
        spot_id = data["spot_id"]

        try:

            lot = ParkingLot.query.filter_by(id=lot_id).with_for_update().first()

            error = validate_lot_active(lot)
            if error:
                return {"message": error[0]}, error[1]

            if lot.user_id != user_id:
                return {"message": "Unauthorized"}, 403

            floor = Floor.query.filter_by(
                parking_lot_id=lot_id,
                floor_id=floor_id
            ).with_for_update().first()

            error = validate_floor_active(floor)
            if error:
                return {"message": error[0]}, error[1]

            spot = ParkingSpot.query.filter_by(
                floor_id=floor.id,
                spot_id=spot_id
            ).with_for_update().first()

            error = validate_spot_blockable(spot)
            if error:
                return {"message": error[0]}, error[1]

            occupied_spot = db.session.query(ParkingSpot).filter(
                ParkingSpot.id == spot.id,
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
            ).with_for_update().first()

            if not occupied_spot:
                spot.available = AvailableStatus.BLOCK
                status = "Blocked"
            else:
                spot.available = AvailableStatus.PENDING
                check_and_block_spot.delay(spot.id)
                status = "Pending"

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return {"message": f"error : {str(e)}"}, 500

        return {
            "spot_id": spot_id,
            "status": status,
            "message": "Block spot request processed"
        }, 200