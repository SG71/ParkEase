from flask_restful import Resource
from models import ParkingBooking, ParkingSpot, Floor, BookingStatus, UserType
from flask_jwt_extended import get_jwt_identity
from schemas.activebooking import ActiveBooking
from sqlalchemy.orm import selectinload
from rolecheck.role_required import role_required
from extensions import redis_client
import json

class UserDashboard(Resource):

    def options(self):
        return {}, 200
     
    @role_required(UserType.PARKING_USER)
    def get(self):

        schema = ActiveBooking(many=True)

        user_id = int(get_jwt_identity())

        cache_key = f"user:{user_id}:active_dashboard:v1"

        try:
            cached_data = redis_client.get(cache_key)
        except Exception:
            cached_data = None

        if cached_data:
            return json.loads(cached_data), 200

        records = (
            ParkingBooking.query.options(
                selectinload(ParkingBooking.spot)
                .selectinload(ParkingSpot.floor)
                .selectinload(Floor.parking_lot)
            )
            .filter_by(
                user_id=user_id,
                status=BookingStatus.BOOKING_ACTIVE
            )
            .order_by(ParkingBooking.parking_timestamp)
            .all()
        )

        result = {
            "active_bookings": schema.dump(records),
            "user_id": user_id
        }

        try:
            redis_client.setex(cache_key, 30, json.dumps(result))
        except Exception:
            pass  

        return result, 200