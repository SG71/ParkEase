from flask_restful import Resource
from rolecheck.role_required import role_required
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import db, UserType, ParkingLot, Floor, ParkingSpot, AvailableStatus, BookingStatus
from sqlalchemy.exc import IntegrityError
from schemas import AddFloorSchema
from marshmallow import ValidationError
from services.availability_checks import validate_lot_active

class AddFloor(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        schema = AddFloorSchema()
        user_id = int(get_jwt_identity())

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot = ParkingLot.query.get(data["lot_id"])

        if not lot:
            return {"message": "Parking lot not found"}, 404

        if lot.user_id != user_id:
            return {"message": "Unauthorized access"}, 403

        error = validate_lot_active(lot)
        if error:
            return {"message": error[0]}, error[1] 

        try:
            all_spots = []
            floors = []

            for floor_data in data["floor"]:

                floor_number = floor_data.get("floor_number")
                total_spots = floor_data.get("total_number_of_spots")
                available = floor_data.get("available", "ACTIVE")

                floor = Floor(
                    parking_lot_id=lot.id,
                    floor_id=floor_number,
                    available=AvailableStatus(available)
                )

                db.session.add(floor)
                db.session.flush() 

                for i in range(1, total_spots + 1):
                    all_spots.append(
                        ParkingSpot(
                            floor_id=floor.id,
                            spot_id=i,
                            status=BookingStatus.SPOT_AVAILABLE,
                            available=AvailableStatus.ACTIVE
                        )
                    )

                floors.append(floor)

            db.session.add_all(all_spots)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            return {
                "message": "Duplicate floor number already exists in this parking lot"
            }, 409

        except Exception as e:
            db.session.rollback()
            return {
                "message": "Something went wrong",
                "error": str(e)
            }, 500

        return {"message": "Floor successfully created"}, 201