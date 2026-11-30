from flask_restful import Resource
from models import UserType, ParkingSpot, Floor, ParkingLot, db
from rolecheck.role_required import role_required
from flask import request
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import get_jwt_identity
from marshmallow import ValidationError
from schemas import AddSpotsSchema
from sqlalchemy import func
from services.availability_checks import (
    validate_lot_active,
    validate_floor_active
)

class AddSpots(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        schema = AddSpotsSchema()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot_id = data["lot_id"]
        floors_to_update = data["floor"]

        lot = ParkingLot.query.get(lot_id)

        if not lot:
            return {"message": "Parking lot not found"}, 404

        if lot.user_id != user_id:
            return {"message": "Unauthorized access"}, 403
        
        error = validate_lot_active(lot)
        if error:
            return {"message": error[0]}, error[1]

        try:
            all_spots = []

            for floor_data in floors_to_update:

                floor_number = floor_data.get("floor_number")
                new_spots = floor_data.get("new_spots")

                floor = db.session.query(Floor).filter_by(parking_lot_id=lot_id, floor_id=floor_number).with_for_update().first()

                if not floor:
                    return {"message": f"Floor {floor_number} is not available"}, 404
                
                error = validate_floor_active(floor)
                if error:
                    return {"message": error[0]}, error[1]

                last_spot = db.session.query(func.max(ParkingSpot.spot_id)).filter(ParkingSpot.floor_id == floor.id).with_for_update().scalar() or 0

                spot_objects = [
                    ParkingSpot(
                        floor_id=floor.id,
                        spot_id=last_spot + i + 1
                    )
                    for i in range(new_spots)
                ]

                all_spots.extend(spot_objects)

            db.session.add_all(all_spots)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            return {"message": "Duplicate spot detected"}, 409

        except Exception as e:
            db.session.rollback()
            return {
                "message": "Something went wrong",
                "error": str(e)
            }, 500

        return {
            "message": "Spots successfully added"
        }, 200