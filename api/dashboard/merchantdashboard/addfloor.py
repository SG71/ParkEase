from flask_restful import Resource
from rolecheck.role_required import role_required
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import ParkingLot, Floor, ParkingSpot, db, UserType
from sqlalchemy.exc import IntegrityError

class AddFloor(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())

        data = request.get_json()

        lot_id = data.get('lot_id')
        floors = data.get('floor', [])

        if not isinstance(floors, list) or len(floors) == 0:
            return {"message": "Floors data is required"}, 400
            
        if lot_id is None:
            return {"message": "Lot ID is required"}, 400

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

            seen_floor = set()

            for floor_data in floors:

                floor_number = floor_data.get("floor_number")
                total_number_of_spots = floor_data.get("total_number_of_spots")

                if floor_number is None or total_number_of_spots is None:
                    return {"message": "Each floor must have floor number and total number of spots"}, 400

                try:
                    floor_number = int(floor_number)
                    total_spots = int(total_number_of_spots)
                except ValueError:
                    return {"message": "Floor number and total number of spots must be integers"}, 422

                if floor_number in seen_floor:
                    return {"message": f"Duplicate floor number {floor_number}"}, 422

                seen_floor.add(floor_number)

                if total_spots <= 0:
                    return {"message": "Total number of spots must be greater than 0"}, 422

                new_floor = Floor(
                    parking_lot_id=lot.id,
                    floor_id=floor_number
                )

                db.session.add(new_floor)
                db.session.flush()

                spot_objects = [
                    ParkingSpot(
                        floor_id=new_floor.id,
                        spot_id=i
                    )
                    for i in range(1, total_spots + 1)
                ]

                db.session.bulk_save_objects(spot_objects)

            db.session.commit()
                
        except IntegrityError:
            db.session.rollback()

            return {
                "message": "Duplicate floor number already exists in this parking lot"
            }, 409
        
        except Exception as e:
            db.session.rollback()
            return {"message" : "Something went wrong",
                    "error" : str(e)
                   }

        return {
            "message": "Floor successfully created"
        }, 201
   



