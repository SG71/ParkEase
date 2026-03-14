from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from models import Floor, ParkingSpot, ParkingLot, AvailableStatus, BookingStatus, UserType, db
from rolecheck.role_required import role_required
from background_tasks.blockspot import check_and_block_spot

class BlockSpot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON body"}, 400

        lot_id = data.get("lot_id")
        floor_id = data.get("floor_id")
        spot_id = data.get("spot_id")

        if not lot_id or not floor_id or not spot_id:
            return {"message": "lot_id, floor_id and spot_id required"}, 400

        try:

            # Lock lot
            lot = ParkingLot.query.filter_by(id=lot_id).with_for_update().first()

            if not lot:
                return {"message": "Lot not found"}, 404

            if lot.user_id != user_id:
                return {"message": "Unauthorized"}, 403

            floor = Floor.query.filter_by(
                parking_lot_id=lot_id,
                floor_id=floor_id
            ).with_for_update().first()

            if not floor:
                return {"message": "Floor not found"}, 404

            spot = ParkingSpot.query.filter_by(
                floor_id=floor.id,
                spot_id=spot_id
            ).with_for_update().first()

            if not spot:
                return {"message": "Spot not found"}, 404

            if spot.available == AvailableStatus.BLOCK:
                return {"message": "Spot already blocked"}, 400

            if spot.available == AvailableStatus.DELETE:
                return {"message": "Spot already deleted"}, 400

            if spot.available == AvailableStatus.PENDING:
                return {"message": "Spot action already pending"}, 400

            occupied_spot = db.session.query(ParkingSpot).filter(
                ParkingSpot.id == spot.id,
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
            ).with_for_update().limit(1).first()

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