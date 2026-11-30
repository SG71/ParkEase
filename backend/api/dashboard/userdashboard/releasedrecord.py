from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from models import ParkingBooking, ParkingSpot, Floor, UserType, BookingStatus
from sqlalchemy.orm import selectinload
from schemas.releasedrecord import CompletedBooking
from rolecheck.role_required import role_required
from extensions import redis_client
import json

class ReleasedRecord(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self):
        
        schema = CompletedBooking(many=True)

        user_id = int(get_jwt_identity())

        cache_key = f"user:{user_id}:released_records:v1"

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
                status=BookingStatus.BOOKING_COMPLETED
            )
            .order_by(ParkingBooking.parking_timestamp)
            .all()
        )

        result = {
            "message": "Released record list",
            "released_records": schema.dump(records)
        }

        TTL = 120

        try:
            redis_client.setex(cache_key, TTL, json.dumps(result))
        except Exception:
            pass

        return result, 200