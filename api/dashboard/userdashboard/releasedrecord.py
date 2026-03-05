from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from models import ParkingBooking, ParkingSpot, Floor, UserType, BookingStatus
from sqlalchemy.orm import selectinload
from schemas.releasedrecord import CompletedBooking
from rolecheck.role_required import role_required

class ReleasedRecord(Resource):

    schema = CompletedBooking(many = True)
    
    @role_required(UserType.PARKING_USER)
    def get(self):
        user_id = int(get_jwt_identity())

        records = (
            ParkingBooking.query.options(selectinload(ParkingBooking.spot).selectinload(ParkingSpot.floor).selectinload(Floor.parking_lot))
            .filter_by(user_id=user_id, status=BookingStatus.BOOKING_COMPLETED).order_by(ParkingBooking.parking_timestamp).all()
        )

        return {
            "message": "Released record list",
            "released_records": self.schema.dump(records)
        }, 200
