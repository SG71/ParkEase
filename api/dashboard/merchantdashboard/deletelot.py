from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import db, ParkingLot, Floor, ParkingSpot, BookingStatus, AvailableStatus, UserType
from rolecheck.role_required import role_required
from background_tasks.deletelot import check_and_delete_lot
from schemas import LotID
from marshmallow import ValidationError
from services.availability_checks import validate_lot_deletable

class DeleteLot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json()

        schema = LotID()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot_id = data["lot_id"]

        try:

            lot = ParkingLot.query.filter_by(id=lot_id).with_for_update().first()

            if not lot:
                return {"message": "Parking lot not found"}, 404

            error = validate_lot_deletable(lot)
            if error:
                return {"message": error[0]}, error[1]


            if lot.available == AvailableStatus.PENDING:
                return {"message": "Lot deletion already pending"}, 400

            occupied_spot = db.session.query(ParkingSpot).join(
                Floor, ParkingSpot.floor_id == Floor.id
            ).filter(
                Floor.parking_lot_id == lot_id,
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
            ).with_for_update().limit(1).first()

            if not occupied_spot:

                lot.available = AvailableStatus.DELETE
                status = "Deleted"

            else:

                lot.available = AvailableStatus.PENDING
                check_and_delete_lot.delay(lot.id)
                status = "Pending"

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return {"message": f"error : {str(e)}"}, 500

        return {
            "status": status,
            "message": "Deleted lot request processed"
        }, 200