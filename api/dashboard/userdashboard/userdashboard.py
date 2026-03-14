from flask_restful import Resource
from models import ParkingBooking, ParkingSpot, Floor, BookingStatus, UserType
from flask_jwt_extended import get_jwt_identity
from schemas.activebooking import ActiveBooking
from sqlalchemy.orm import selectinload
from rolecheck.role_required import role_required
    
class UserDashboard(Resource):

    schema = ActiveBooking(many = True)

    @role_required(UserType.PARKING_USER)
    def get(self):
        
        user_id = int(get_jwt_identity())

        records = (
            ParkingBooking.query.options(selectinload(ParkingBooking.spot).selectinload(ParkingSpot.floor).selectinload(Floor.parking_lot))
            .filter_by(user_id=user_id, status=BookingStatus.BOOKING_ACTIVE).order_by(ParkingBooking.parking_timestamp).all()
        )

        return {
                "active_bookings" : self.schema.dump(records),
                "user id" : user_id
               }, 200
