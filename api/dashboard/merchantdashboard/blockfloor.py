from flask import request
from flask_restful import Resource
from models import Floor, ParkingSpot, AvailableStatus, BookingStatus, UserType, ParkingLot, db
from rolecheck.role_required import role_required
from flask_jwt_extended import get_jwt_identity
from background_tasks.blockfloor import check_and_block_floor
from marshmallow import ValidationError
from schemas import LotFloorSchema
from services.availability_checks import (
    validate_lot_active,
    validate_floor_blockable
)

class BlockFloor(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json()

        schema = LotFloorSchema()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot_id = data["lot_id"]
        floor_id = data["floor_id"]

        try:

            lot = ParkingLot.query.get(lot_id)

            if not lot:
                return {"message": "Parking lot not found"}, 404

            if lot.user_id != user_id:
                return {"message": "Unauthorized access"}, 403

            floor = Floor.query.filter_by(
                parking_lot_id=lot_id,
                floor_id=floor_id
            ).with_for_update().first()

            if not floor:
                return {"message": "Floor not found"}, 404

            error = validate_lot_active(lot)
            if error:
                return {"message": error[0]}, error[1]

            error = validate_floor_blockable(floor)
            if error:
                return {"message": error[0]}, error[1]

            occupied_spot = db.session.query(ParkingSpot).filter(
                ParkingSpot.floor_id == floor.id,
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
            ).with_for_update().limit(1).first()

            if not occupied_spot:
                floor.available = AvailableStatus.BLOCK
                status = "Blocked"

            else:
                floor.available = AvailableStatus.PENDING
                check_and_block_floor.delay(floor.id)
                status = "Pending"

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return {"message": f"error : {str(e)}"}, 500

        return {
            "floor_id": floor.floor_id,
            "status": status,
            "message": "Block floor request processed"
        }, 200