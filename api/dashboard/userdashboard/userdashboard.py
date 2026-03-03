from flask_restful import Resource
from models import ParkingBooking, ParkingSpot, Floor
from flask_jwt_extended import get_jwt, jwt_required, get_jwt_identity
from models.booking_status import BookingStatus
from schemas.activebooking import ActiveBooking
from sqlalchemy.orm import selectinload
from rolecheck import role_required
from models.user_type import UserType
    
class UserDashboard(Resource):

    schema = ActiveBooking(many = True)

    @role_required(UserType.PARKING_USER)
    def get(self):
        
        user_id = int(get_jwt_identity())

        records = (
            ParkingBooking.query.options(selectinload(ParkingBooking.spot).selectinload(ParkingSpot.floor).selectinload(Floor.parking_lot))
            .filter_by(user_id=user_id, status=BookingStatus.BOOKING_ACTIVE).order_by(ParkingBooking.parking_timestamp).all()
        )

        return {"active_bookings" : self.schema.dump(records)}, 200
