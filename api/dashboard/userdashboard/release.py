from flask_restful import Resource
from models import db, ParkingSpot, ParkingBooking, ParkingLot, Floor, BookingStatus, UserType, AvailableStatus
from datetime import datetime, timezone
from flask_jwt_extended import get_jwt_identity
from flask import request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func
from rolecheck.role_required import role_required
from background_tasks import (
    check_and_delete_spot, check_and_block_floor,
    check_and_block_lot, check_and_block_spot,
    check_and_delete_floor, check_and_delete_lot
)
from extensions import redis_client

class Release(Resource):

    @role_required(UserType.PARKING_USER)
    def post(self):

        user_id = int(get_jwt_identity())
        
        data = request.get_json() or {}

        try:
            lot_id = int(data.get('lot_id'))
            floor_id = int(data.get('floor_id'))
            spot_id = int(data.get('spot_id'))
        except (TypeError, ValueError):
            return {"message": "Invalid IDs"}, 400

        if lot_id <= 0 or floor_id <= 0 or spot_id <= 0:
            return {"message": "Only positive IDs allowed"}, 400

        lot = ParkingLot.query.filter(
            ParkingLot.id == lot_id,
            ParkingLot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
        ).first()
        if not lot:
            return {"message": "Lot not found"}, 404

        floor = Floor.query.filter(
            Floor.parking_lot_id == lot_id,
            Floor.floor_id == floor_id,
            Floor.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
        ).first()
        if not floor:
            return {"message": "Floor not found"}, 404

        spot = ParkingSpot.query.filter(
            ParkingSpot.floor_id == floor.id,
            ParkingSpot.spot_id == spot_id,
            ParkingSpot.available.in_([AvailableStatus.ACTIVE, AvailableStatus.PENDING])
        ).with_for_update().first()

        if not spot:
            return {"message": "Spot not found"}, 404

        if spot.status != BookingStatus.SPOT_BOOKED:
            return {"message": "Spot is not currently occupied"}, 400

        floor_key = f"floor:{floor.id}:available_spots"
        active_key = f"user:{user_id}:active_booking"

        redis_updated = False  

        try:
            curr_booking = ParkingBooking.query.filter_by(
                user_id=user_id,
                spot_id=spot.id,
                status=BookingStatus.BOOKING_ACTIVE
            ).with_for_update().first()

            if not curr_booking:
                return {"message": "No active booking found for this user"}, 403

            if curr_booking.status == BookingStatus.BOOKING_COMPLETED:
                return {"message": "Booking already completed"}, 400

            leaving_timestamp = curr_booking.leaving_timestamp or datetime.now(timezone.utc)
            curr_booking.leaving_timestamp = leaving_timestamp
            curr_booking.status = BookingStatus.BOOKING_COMPLETED

            spot.status = BookingStatus.SPOT_AVAILABLE

            booking_currency = curr_booking.currency
            exchange_rate = curr_booking.exchange_rate
            total_hour = curr_booking.get_total_hour
            total_cost = curr_booking.get_total_cost

            db.session.commit()

            if redis_client.exists(floor_key):
                redis_client.incr(floor_key)
            else:
                actual = db.session.query(func.count(ParkingSpot.id)).filter(
                    ParkingSpot.floor_id == floor.id,
                    ParkingSpot.status == BookingStatus.SPOT_AVAILABLE
                ).scalar()
                redis_client.setex(floor_key, 300, actual)

            redis_updated = True

            try:
                redis_client.delete(active_key)
            except Exception:
                pass 

            dashboard_key = f"user:{user_id}:active_dashboard:v1"
            released_key = f"user:{user_id}:released_records:v1"

            try:
                redis_client.delete(dashboard_key)
                redis_client.delete(released_key)
            except:
                pass

            check_and_block_spot.delay(spot.id)
            check_and_delete_spot.delay(spot.id)

            check_and_block_floor.delay(floor.id)
            check_and_delete_floor.delay(floor.id)

            check_and_block_lot.delay(lot.id)
            check_and_delete_lot.delay(lot.id)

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

            if redis_updated:
                try:
                    redis_client.decr(floor_key)
                except Exception:
                    pass

            return {
                "message": "Release failed",
                "error": str(e)
            }, 500