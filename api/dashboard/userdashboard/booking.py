from flask_restful import Resource
from flask import request
from flask_jwt_extended import get_jwt_identity
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from geoalchemy2.elements import WKTElement
from zoneinfo import ZoneInfo
from models import db, ParkingLot, User, Floor, ParkingSpot, ParkingBooking, UserType, BookingStatus, AvailableStatus
from rolecheck.role_required import role_required
from currency import currency
from forex_python.converter import CurrencyRates, RatesNotAvailableError

class Booking(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "Missing data"}, 400
        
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

        if not user_coords or not all(user_coords):
            return {"message": "User location not set"}, 400

        user_lat, user_lng = user_coords

        if not (-90 <= user_lat <= 90) or not (-180 <= user_lng <= 180):
            return {"message": "Invalid user coordinates"}, 400

        user_point = WKTElement(f"POINT({user_lng} {user_lat})", srid=4326)

        distance_expr = func.ST_DistanceSphere(
            ParkingLot.location_coordinates,
            user_point
        ).label("distance")

        try:
            lots_with_distance = (
                db.session.query(ParkingLot, distance_expr)
                .filter(
                    ParkingLot.location_coordinates.isnot(None),
                    ParkingLot.available == AvailableStatus.ACTIVE,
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

        user = User.query.get(user_id)
        user_country_code = user.country_code
        results = []

        c = CurrencyRates()

        conversion_applied_any = False

        for lot, distance in lots_with_distance:

            available_spots = 0

            for floor in lot.floors:
                if floor.available == AvailableStatus.ACTIVE:
                    for spot in floor.spots:
                        if (
                            spot.available == AvailableStatus.ACTIVE
                            and spot.status == BookingStatus.SPOT_AVAILABLE
                        ):
                            available_spots += 1

            if available_spots == 0:
                continue

            distance_km = round(distance / 1000, 2)
            eta_minutes = max(1, round((distance_km / 30) * 60))

            lot_currency = currency.get(lot.country)
            if not lot_currency:
                continue  

            converted_price = float(lot.price)
            exchange_rate = 1.0
            final_currency = lot_currency
            conversion_applied = False

            if user_country_code != lot.country:
                user_currency = currency.get(user_country_code)
                if user_currency:
                    try:
                        exchange_rate = c.get_rate(lot_currency, user_currency)
                        converted_price = converted_price * exchange_rate
                        final_currency = user_currency
                        conversion_applied = True
                    except RatesNotAvailableError:
                        pass 
            
            conversion_applied_any = conversion_applied_any or conversion_applied

            results.append({
                "lot_id": lot.id,
                "location_name": lot.location_name,
                "original_price": float(lot.price),
                "original_currency": lot_currency,
                "converted_price": round(converted_price, 2),
                "user_currency": final_currency,
                "exchange_rate": round(exchange_rate, 4),
                "distance_km": distance_km,
                "eta_minutes": eta_minutes,
                "available_spots": available_spots,
                "address": lot.full_address
            })

        if not results:
            return {"message": "No available spots in this range"}, 404

        results.sort(key=lambda x: (x["converted_price"], x["distance_km"]))

        return {
            "radius_km": radius_km,
            "total_results": len(results),
            "parking_lots": results,
            "conversion": conversion_applied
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
        
        existing_booking = ParkingBooking.query.filter_by(
            user_id=user_id,
            status=BookingStatus.BOOKING_ACTIVE
        ).first()

        if existing_booking:
            return {"message": "User already has an active booking"}, 400

        try:

            with db.session.begin():

                lot = ParkingLot.query.filter_by(id=lot_id, available=AvailableStatus.ACTIVE).first()
                if not lot:
                    return {"message": "Lot not found"}, 404

                floor = Floor.query.filter_by(
                    parking_lot_id=lot_id,
                    floor_id=floor_id,
                    available=AvailableStatus.ACTIVE
                ).first()

                if not floor:
                    return {"message": "Floor not found"}, 404
                
                spot = db.session.execute(
                    select(ParkingSpot)
                    .where(
                        ParkingSpot.spot_id == spot_id,
                        ParkingSpot.floor_id == floor.id,
                        ParkingSpot.available == AvailableStatus.ACTIVE
                    )
                    .with_for_update()
                ).scalar_one_or_none()

                if not spot:
                    return {"message": "Spot not found"}, 404

                if spot.status == BookingStatus.SPOT_BOOKED:
                    return {"message": "Spot already booked"}, 400

                spot.status = BookingStatus.SPOT_BOOKED

                user = User.query.get(user_id)
                if not user:
                    return {"message": "User not found"}, 404
            
                user_country_code = user.country_code
                lot_country_code = lot.country

                cost_per_unit = float(lot.price)
                lot_currency = currency.get(lot_country_code) 

                if not lot_currency:
                    return {"message": f"Currency not defined for lot country {lot_country_code}"}, 500
                
                exchange_rate = 1.0
                final_currency = lot_currency

                if user_country_code != lot_country_code:
                    user_currency = currency.get(user_country_code)
                    if not user_currency:
                        return {"message": f"Currency not found for user country {user_country_code}"}, 400

                    try:
                        c = CurrencyRates()
                        exchange_rate = c.get_rate(lot_currency, user_currency)
                        cost_per_unit = cost_per_unit * exchange_rate
                        final_currency = user_currency
                    except RatesNotAvailableError:
                        return {"message": "Exchange rate not available"}, 500

                reservation = ParkingBooking(
                    spot_id=spot.id,
                    user_id=user.id,
                    cost_per_unit=cost_per_unit,
                    parking_timezone=timezone,
                    currency=final_currency,
                    exchange_rate=exchange_rate
                )

                db.session.add(reservation)

        except IntegrityError:
            db.session.rollback()
            return {"message": "Spot already booked"}, 409

        except SQLAlchemyError as e:
            db.session.rollback()
            return {"message": "Booking failed", "error": str(e)}, 500
        
        return {
                "message": "Booking Successful",
                "booking": {
                    "booking_id": reservation.id,
                    "spot": spot.full_spot_id,
                    "cost": float(reservation.cost_per_unit)
                           }
               }, 200