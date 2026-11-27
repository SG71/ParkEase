from flask_restful import Resource
from schemas import ActiveBooking, CompletedBooking, User as UserOutput, UserID
from models import ParkingBooking, ParkingSpot, Floor, User, UserType, BookingStatus
from sqlalchemy.orm import selectinload
from flask import request
from rolecheck.role_required import role_required
from extensions import redis_client
import json
from marshmallow import ValidationError

class SearchUser(Resource):

    @role_required(UserType.ADMIN)
    def get(self):

        schema1 = ActiveBooking(many = True)
        schema2 = CompletedBooking(many = True)
        schema3 = UserOutput()
        ID = UserID()

        try:
            check = ID.load(request.args)
        except ValidationError as err:
            return {
                "message": "Validation failed",
                "errors": err.messages
            }, 400
        
        user_id = check.get("user_id")

        cache_key = f"user:{user_id}"

        try:
            cache_data = redis_client.get(cache_key)
        except Exception:
            cache_data = None

        if cache_data:
            return json.loads(cache_data), 200
        
        user = User.query.filter_by(id=int(user_id)).first()

        if not user:
            return {"message" : "User not found"}, 404

        active_booking = (
            ParkingBooking.query.options(selectinload(ParkingBooking.spot).selectinload(ParkingSpot.floor).selectinload(Floor.parking_lot))
            .filter_by(user_id = user_id, status=BookingStatus.BOOKING_ACTIVE).order_by(ParkingBooking.parking_timestamp).all()
        )

        completed_booking = (
            ParkingBooking.query.options(selectinload(ParkingBooking.spot).selectinload(ParkingSpot.floor).selectinload(Floor.parking_lot))
            .filter_by(user_id = user_id, status=BookingStatus.BOOKING_COMPLETED).order_by(ParkingBooking.parking_timestamp).all()
        )

        result = {
            "message": "User Details along with parking history",
            "user_data": schema3.dump(user),
            "active_booking": schema1.dump(active_booking),
            "completed_booking" : schema2.dump(completed_booking)
        }

        TTL = 120

        redis_client.setex(cache_key, TTL, json.dumps(result))

        return result, 200


