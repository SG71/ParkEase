from flask_restful import Resource
from flask import request
from sqlalchemy.orm import selectinload
from rolecheck.role_required import role_required
from models import ParkingLot, Floor, User as UserModel
from schemas import Lot, User as UserSchema, LotID
from models.user_type import UserType
from extensions import redis_client
import json
from marshmallow import ValidationError

class SearchParkingLot(Resource):

    @role_required(UserType.ADMIN)
    def get(self):

        ID = LotID()
        lot = Lot()
        user = UserSchema()

        try:
            check = ID.load(request.args)
        except ValidationError as err:
            return {
                "message": "Validation failed",
                "errors": err.messages
            }, 400
        
        lot_id = check.get("lot_id")
        
        cache_key = f"parkinglot:{lot_id}"

        try:
            cache_data = redis_client.get(cache_key)
        except Exception:
            cache_data = None

        if cache_data:
                return json.loads(cache_data), 200
        
        parking_lot = (
            ParkingLot.query
            .options(
                selectinload(ParkingLot.floors)      
                .selectinload(Floor.spots)           
            )
            .filter_by(id=lot_id)
            .first()
        )

        if not parking_lot:
            return {"message": "Parking lot not found"}, 404

        user_data = UserModel.query.get(parking_lot.user_id)

        result = {
            "message": "Parking lot details retrieved successfully",
            "parking_lot": lot.dump(parking_lot),
            "user": user.dump(user_data)
        }

        TTL = 120
        try:
            redis_client.setex(cache_key, TTL, json.dumps(result))
        except Exception:
            pass

        return result, 200