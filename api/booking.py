from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from flask_restful import Resource
from flask import request
from models import db, ParkingLot, ParkingSpot, ParkingBooking, Floor
from flask_jwt_extended import get_jwt_identity, jwt_required
from zoneinfo import ZoneInfo
from models.booking_status import BookingStatus

class Booking(Resource):

    @jwt_required()
    def post(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON data"}, 400

        spot_id = data.get('spot_id')
        lot_id = data.get('lot_id')
        floor_id = data.get('floor_id')
        timezone = data.get('timezone', "UTC")
        try:
            _ = ZoneInfo(timezone)
        except Exception:
            timezone = "UTC"  

        try:
            lot_id = int(lot_id)
            floor_id = int(floor_id)
            spot_id = int(spot_id)
        except (TypeError, ValueError):
            return {"message": "Invalid IDs"}, 400
        
        if lot_id <= 0 or spot_id <= 0 or floor_id <= 0:
            return {"message": "Only positive IDs"}, 400

        if not spot_id or not lot_id or not floor_id:
            return {"message": "spot_id, lot_id, and floor_id required"}, 400

        lot = ParkingLot.query.filter_by(id=lot_id).first()
        if not lot:
            return {"message": "Lot not found"}, 404

        floor = Floor.query.filter_by(parking_lot_id=lot_id, floor_id=floor_id).first()

        if not floor:
            return {"message": "Floor not found"}, 404

        try:
            spot = db.session.execute(
                select(ParkingSpot)
                .where(ParkingSpot.spot_id == spot_id, ParkingSpot.floor_id == floor.id)
                .with_for_update()
            ).scalar_one_or_none()

            if not spot:
                return {"message": "Spot not found"}, 404

            if spot.status == BookingStatus.SPOT_BOOKED:
                return {"message": "Spot already booked"}, 400

            spot.status = BookingStatus.SPOT_BOOKED

            reservation = ParkingBooking(
                spot_id=spot.id,  
                user_id=user_id,
                cost_per_unit=lot.price,
                parking_timezone=timezone
            )

            db.session.add(reservation)
            db.session.commit()

            return {
                "message": "Booking Successful",
                "booking": {
                    "booking_id": reservation.id,
                    "spot": spot.full_spot_id,
                    "cost": float(reservation.cost_per_unit)
                }
            }, 200

        except SQLAlchemyError as e:
            db.session.rollback()
            return {"message": "Booking failed", "error": str(e)}, 500
