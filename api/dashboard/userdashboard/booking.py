from flask_restful import Resource
from flask import request
from flask_jwt_extended import get_jwt_identity
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError
from geoalchemy2.elements import WKTElement
from zoneinfo import ZoneInfo
from models import db, ParkingLot, User, Floor, ParkingSpot, ParkingBooking
from models.booking_status import BookingStatus
from rolecheck import role_required
from models.user_type import UserType

class Booking(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        radius_param = data.get("radius_km", "5")

        try:
            radius_km = float(radius_param)
        except (TypeError, ValueError):
            return {"message": "radius_km must be a number"}, 400

        if radius_km <= 0:
            return {"message": "radius_km must be positive"}, 400

        if radius_km > 50:
            return {"message": "radius_km cannot exceed 50 km"}, 400

        radius_m = radius_km * 1000

        user_coords = db.session.query(
            func.ST_Y(User.current_location),
            func.ST_X(User.current_location)
        ).filter(User.id == user_id).first()

        if not user_coords:
            return {"message": "User not found"}, 404

        if not user_coords[0] or not user_coords[1]:
            return {"message": "User location not set"}, 400

        user_lat, user_lng = user_coords

        if not (-90 <= user_lat <= 90) or not (-180 <= user_lng <= 180):
            return {"message": "Invalid user coordinates"}, 400

        user_point = WKTElement(f"POINT({user_lng} {user_lat})", srid=4326)

        distance_expr = func.ST_Distance(
            ParkingLot.location_coordinates,
            user_point
        ).label("distance")

        try:
            lots_with_distance = (
                db.session.query(ParkingLot, distance_expr)
                .filter(
                    ParkingLot.location_coordinates.isnot(None),
                    func.ST_DWithin(
                        ParkingLot.location_coordinates,
                        user_point,
                        radius_m
                    )
                )
                .options(
                    selectinload(ParkingLot.floors)
                    .selectinload(Floor.spots)
                )
                .all()
            )
        except Exception as e:
            return {"message": "Search failed", "error": str(e)}, 500

        if not lots_with_distance:
            return {"message": "No parking found in this range"}, 404

        results = []

        for lot, distance in lots_with_distance:

            available_spots = sum(
                1
                for floor in lot.floors
                for spot in floor.spots
                if spot.status == BookingStatus.SPOT_AVAILABLE
            )

            if available_spots == 0:
                continue

            distance_km = round(distance / 1000, 2)
            eta_minutes = max(1, round((distance_km / 30) * 60))

            results.append({
                "lot_id": lot.id,
                "location_name": lot.location_name,
                "price_per_hour": lot.price,
                "distance_km": distance_km,
                "eta_minutes": eta_minutes,
                "available_spots": available_spots,
                "address": lot.full_address
            })

        if not results:
            return {"message": "No available spots in this range"}, 404

        results.sort(key=lambda x: (x["price_per_hour"], x["distance_km"]))

        return {
            "radius_km": radius_km,
            "total_results": len(results),
            "parking_lots": results
        }, 200


    @role_required(UserType.PARKING_USER)
    def post(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON data"}, 400

        try:
            lot_id = int(data.get('lot_id'))
            floor_id = int(data.get('floor_id'))
            spot_id = int(data.get('spot_id'))
        except (TypeError, ValueError):
            return {"message": "Invalid IDs"}, 400

        if lot_id <= 0 or floor_id <= 0 or spot_id <= 0:
            return {"message": "Only positive IDs allowed"}, 400

        timezone = data.get("timezone", "UTC")
        try:
            _ = ZoneInfo(timezone)
        except Exception:
            timezone = "UTC"

        lot = ParkingLot.query.filter_by(id=lot_id).first()
        if not lot:
            return {"message": "Lot not found"}, 404

        floor = Floor.query.filter_by(
            parking_lot_id=lot_id,
            floor_id=floor_id
        ).first()

        if not floor:
            return {"message": "Floor not found"}, 404

        try:
            spot = db.session.execute(
                select(ParkingSpot)
                .where(
                    ParkingSpot.spot_id == spot_id,
                    ParkingSpot.floor_id == floor.id
                )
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