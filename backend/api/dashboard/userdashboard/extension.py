from flask_restful import Resource
from flask import request
from flask_jwt_extended import get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from models import (
    db, ParkingBooking, ParkingLot, Floor, ParkingSpot,
    BookingStatus, UserType, AvailableStatus, User
)
from rolecheck.role_required import role_required
from background_tasks import send_email_task
from schemas import ExtendBookingSchema
from marshmallow import ValidationError

class ExtendBooking(Resource):

    @role_required(UserType.PARKING_USER)
    def post(self):

        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)

        schema = ExtendBookingSchema()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot_id = data["lot_id"]
        floor_id = data["floor_id"]
        spot_id = data["spot_id"]
        new_leaving = data["new_leaving_timestamp"]

        try:
            with db.session.begin():

                lot = ParkingLot.query.filter(
                    ParkingLot.id == lot_id,
                    ParkingLot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
                ).first()

                if not lot:
                    return {"message": "Lot not found"}, 404

                floor = db.session.query(Floor).filter(
                    Floor.parking_lot_id == lot_id,
                    Floor.floor_id == floor_id,
                    Floor.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
                ).first()

                if not floor:
                    return {"message": "Floor not found"}, 404

                spot = db.session.query(ParkingSpot).filter(
                    ParkingSpot.floor_id == floor.id,
                    ParkingSpot.spot_id == spot_id,
                    ParkingSpot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
                ).first()

                if not spot:
                    return {"message": "Spot not found"}, 404

                booking = db.session.query(ParkingBooking).filter(
                    ParkingBooking.user_id == user_id,
                    ParkingBooking.spot_id == spot.id,
                    ParkingBooking.status == BookingStatus.BOOKING_ACTIVE
                ).with_for_update().first()

                if not booking:
                    return {"message": "No active booking found"}, 404

                current_leaving = booking.leaving_timestamp
                current_parking = booking.parking_timestamp

                if new_leaving <= current_leaving:
                    return {"message": "New leaving must be after current leaving"}, 400

                # ✅ FULL overlap check
                overlapping = db.session.query(ParkingBooking).filter(
                    ParkingBooking.spot_id == spot.id,
                    ParkingBooking.id != booking.id,
                    ParkingBooking.status == BookingStatus.BOOKING_ACTIVE,
                    ParkingBooking.parking_timestamp < new_leaving,
                    ParkingBooking.leaving_timestamp > current_parking
                ).first()

                if overlapping:
                    return {"message": "Conflicting booking exists"}, 400

                booking.leaving_timestamp = new_leaving

            # ✅ AFTER COMMIT
            send_email_task.delay(
                user.email,
                f"Booking #{booking.id} Extended",
                f"New leaving time: {new_leaving.isoformat()}"
            )

        except SQLAlchemyError as e:
            return {"message": "Failed to extend booking", "error": str(e)}, 500

        return {
            "message": "Booking extended successfully",
            "booking_id": booking.id,
            "previous_leaving_timestamp": current_leaving.isoformat(),
            "new_leaving_timestamp": new_leaving.isoformat()
        }, 200