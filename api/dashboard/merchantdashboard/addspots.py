from flask_restful import Resource
from models import UserType, ParkingSpot, Floor, ParkingLot, db
from rolecheck.role_required import role_required
from flask import request
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import get_jwt_identity

class AddSpots(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())

        data = request.get_json()

        lot_id = data.get('lot_id')
        floors_to_update = data.get('floor', [])

        if not lot_id:
            return {"message": "Lot ID is required"}, 400
        
        if not isinstance(floors_to_update, list) or not floors_to_update:
            return {"message": "Floors data must be a non-empty list"}, 400

        try:
            lot_id = int(lot_id)
        except ValueError:
            return {"message": "Lot ID must be an integer"}, 400

        if lot_id <= 0:
            return {"message": "Lot ID is invalid"}, 400

        lot = ParkingLot.query.get(lot_id)

        if not lot:
            return {"message": "Parking lot not found"}, 404

        if lot.user_id != user_id:
            return {"message": "Unauthorized access"}, 403
        
        try:

            for floor_data in floors_to_update:

                floor_number = floor_data.get("floor_number")
                new_spots = floor_data.get("new_spots")

                if floor_number is None or new_spots is None:
                    return {"message": "Each floor must have floor number and total number of new spots"}, 400

                try:
                    floor_number = int(floor_number)
                    new_spots = int(new_spots)
                except ValueError:
                    return {"message": "Floor number and total number of spots must be integers"}, 422

                if new_spots <= 0:
                    return {"message": "Total number of new spots must be greater than 0"}, 422

                floor = Floor.query.filter_by(parking_lot_id=lot_id, floor_id=floor_number).first()

                if not floor:
                    return {"message": f"Floor {floor_number} is not available"}, 404

                current_total_spots = Floor.total_spot_count

                spot_objects = [
                    ParkingSpot(
                        floor_id=floor.id,
                        spot_id=i
                    )
                    for i in range(current_total_spots + 1, current_total_spots + new_spots + 1)
                ]

                db.session.bulk_save_objects(spot_objects)

            db.session.commit()
                
        except IntegrityError:
            db.session.rollback()

            return {
                "message": "Duplicate spot detected"
            }, 409
        
        except Exception as e:
            db.session.rollback()
            return {"message" : "Something went wrong",
                    "error" : str(e)
                   }

        return {
            "message": "Spot successfully added for floor"
        }, 200
