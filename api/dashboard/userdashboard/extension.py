from flask_restful import Resource
from flask import request
from flask_jwt_extended import get_jwt_identity
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError
from models import (
    db, ParkingBooking, ParkingLot, Floor, ParkingSpot,
    BookingStatus, UserType, AvailableStatus, User
)
from rolecheck.role_required import role_required
from background_tasks import send_email_task

class ExtendBooking(Resource):

    @role_required(UserType.PARKING_USER)
    def post(self):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        data = request.get_json() or {}

        try:
            lot_id = int(data.get("lot_id"))
            floor_id = int(data.get("floor_id"))
            spot_id = int(data.get("spot_id"))
        except (TypeError, ValueError):
            return {"message": "Invalid lot_id, floor_id, or spot_id"}, 400

        new_leaving_str = data.get("new_leaving_timestamp")
        if not new_leaving_str:
            return {"message": "new_leaving_timestamp is required"}, 400

        try:
            new_leaving = datetime.fromisoformat(new_leaving_str)
        except Exception:
            return {"message": "Invalid new_leaving_timestamp format"}, 400

        try:
            lot = ParkingLot.query.filter(
                ParkingLot.id == lot_id,
                ParkingLot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
            ).first()
            if not lot:
                return {"message": "Lot not found or inactive"}, 404

            floor = Floor.query.filter(
                Floor.id == floor_id,
                Floor.parking_lot_id == lot_id,
                Floor.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
            ).first()
            if not floor:
                return {"message": "Floor not found or inactive"}, 404

            spot = ParkingSpot.query.filter(
                ParkingSpot.id == spot_id,
                ParkingSpot.floor_id == floor.id,
                ParkingSpot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
            ).first()
            if not spot:
                return {"message": "Spot not found or inactive"}, 404

            booking = ParkingBooking.query.filter_by(
                user_id=user_id,
                spot_id=spot.id,
                status=BookingStatus.BOOKING_ACTIVE
            ).with_for_update().first()

            if not booking:
                return {"message": "No active booking found for this spot"}, 404

            current_leaving = booking.leaving_timestamp

            if new_leaving.tzinfo is None:
                if current_leaving.tzinfo is not None:
                    new_leaving = new_leaving.replace(tzinfo=current_leaving.tzinfo)
                else:
                    new_leaving = new_leaving.replace(tzinfo=timezone.utc)

            if new_leaving <= current_leaving:
                return {"message": "New leaving time must be after current leaving time"}, 400

            overlapping_booking = ParkingBooking.query.filter(
                ParkingBooking.spot_id == spot.id,
                ParkingBooking.id != booking.id,
                ParkingBooking.status == BookingStatus.BOOKING_ACTIVE,
                ParkingBooking.parking_timestamp < new_leaving
            ).first()

            if overlapping_booking:
                return {"message": "Cannot extend booking: spot has a conflicting booking"}, 400

            booking.leaving_timestamp = new_leaving
            db.session.commit()

            subject = f"Booking #{booking.id} Extended"
            body = (
                f"Your parking booking #{booking.id} has been extended.\n"
                f"Previous leaving time: {current_leaving.isoformat()}\n"
                f"New leaving time: {new_leaving.isoformat()}\n\n"
                "Thank you for using our parking service!"
            )
            send_email_task.delay(user.email, subject, body)

            return {
                "message": "Booking extended successfully",
                "booking_id": booking.id,
                "previous_leaving_timestamp": current_leaving.isoformat(),
                "new_leaving_timestamp": new_leaving.isoformat()
            }, 200

        except SQLAlchemyError as e:
            db.session.rollback()
            return {"message": "Failed to extend booking", "error": str(e)}, 500