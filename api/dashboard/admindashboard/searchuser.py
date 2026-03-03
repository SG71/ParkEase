from flask_restful import Resource
from schemas import ActiveBooking, CompletedBooking, UserData
from models import ParkingBooking, ParkingSpot, Floor, User
from sqlalchemy.orm import selectinload
from flask import request
from models.booking_status import BookingStatus
from rolecheck import role_required
from models.user_type import UserType

class SearchUser(Resource):

    schema1 = ActiveBooking(many = True)
    schema2 = CompletedBooking(many = True)
    schema3 = UserData()

    @role_required(UserType.ADMIN)
    def post(self):
        
        data = request.get_json

        user_id = data.get("user_id")

        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return {"message": "Invalid IDs"}, 400
        
        if user_id <= 0:
            return {"message": "Only positive IDs"}, 400
        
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

        return {
            "message": "User Details along with parking history",
            "user_data": self.schema3.dump(user),
            "active_booking": self.schema1.dump(active_booking),
            "completed_booking" : self.schema2.dump(completed_booking)
        }, 200


