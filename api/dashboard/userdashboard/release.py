from flask_restful import Resource
from models import db, ParkingSpot, ParkingBooking, ParkingLot, Floor, BookingStatus, UserType
from datetime import datetime, timezone
from flask_jwt_extended import get_jwt_identity
from flask import request
from sqlalchemy.exc import SQLAlchemyError
from rolecheck.role_required import role_required

class Release(Resource):
    @role_required(UserType.PARKING_USER)
    def post(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing data"}, 400

        lot_id = data.get('lot_id')
        floor_id = data.get('floor_id')
        spot_id = data.get('spot_id')

        try:
            lot_id = int(lot_id)
            floor_id = int(floor_id)
            spot_id = int(spot_id)
        except (TypeError, ValueError):
            return {"message": "Invalid IDs"}, 400
        
        if lot_id <= 0 or spot_id <= 0 or floor_id <= 0:
            return {"message": "Only positive IDs"}, 400

        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return {"message": "Lot not found"}, 404

        floor = Floor.query.filter_by(parking_lot_id=lot_id, floor_id=floor_id).first()

        if not floor:
            return {"message": "Floor not found"}, 404

        spot = ParkingSpot.query.filter_by(floor_id=floor.id, spot_id=spot_id).with_for_update().first()

        if not spot:
            return {"message": "Spot not found"}, 404
        
        if spot.status != BookingStatus.SPOT_BOOKED:  
            return {"message": "Spot is not currently occupied"}, 400

        try:
            curr_booking = (
                ParkingBooking.query
                .filter_by(
                    user_id=user_id,
                    spot_id=spot.id,
                    status=BookingStatus.BOOKING_ACTIVE
                )
                .with_for_update()
                .first())

            if not curr_booking:
                return {"message": "No active booking found for this user"}, 403

            leaving_timestamp = datetime.now(timezone.utc)
            
            curr_booking.leaving_timestamp = leaving_timestamp
            curr_booking.status = BookingStatus.BOOKING_COMPLETED

            spot.status = BookingStatus.SPOT_AVAILABLE

            booking_currency = curr_booking.currency
            exchange_rate = curr_booking.exchange_rate

            total_hour = curr_booking.get_total_hour
            total_cost = curr_booking.get_total_cost

            db.session.commit()

            return {
                "message": "Booking successfully completed",
                "booking_id": curr_booking.id,
                "total_cost": round(total_cost, 2),
                "currency": booking_currency,
                "exchange_rate": round(exchange_rate, 4),
                "total_time_in_hours": total_hour
            }, 200

        except SQLAlchemyError as e:
            db.session.rollback()
            return {
                "message": "Release failed",
                "error": str(e)
            }, 500
