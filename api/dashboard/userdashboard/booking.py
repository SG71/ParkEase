from flask_restful import Resource
from flask import request
from flask_jwt_extended import get_jwt_identity
from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from geoalchemy2.elements import WKTElement
from zoneinfo import ZoneInfo
from datetime import datetime
from models import db, ParkingLot, User, Floor, ParkingSpot, ParkingBooking, UserType, BookingStatus, AvailableStatus
from rolecheck.role_required import role_required
from currency import currency
from forex_python.converter import CurrencyRates, RatesNotAvailableError
from extensions import redis_client
import json
from background_tasks import send_email_task

# redis_client.setex(name, time, value): Sets a key in Redis with a value and an expiration time (TTL) in one step
# Parameters:
#     name  → the key to store 
#     time  → expiration time in seconds 
#     value → the value to store 
# Behavior:
#     - The key is automatically deleted after the specified time expires
#     - Useful for caching or temporary data like rate limiting

def get_exchange_rate(lot_currency, user_currency):
    rate_key = f"exchange:{lot_currency}:{user_currency}"
    cached = redis_client.get(rate_key)

    if cached:
        return float(cached)

    c = CurrencyRates()
    try:
        rate = c.get_rate(lot_currency, user_currency)
        redis_client.setex(rate_key, 3600, rate)
        return rate
    except RatesNotAvailableError:
        return 1.0

def get_floor_available_spots(floor_id):
    floor_key = f"floor:{floor_id}:available_spots"
    cached = redis_client.get(floor_key)

    if cached is not None:
        return int(cached)

    count = db.session.query(func.count(ParkingSpot.id)).filter(
        ParkingSpot.floor_id == floor_id,
        ParkingSpot.status == BookingStatus.SPOT_AVAILABLE
    ).scalar()

    redis_client.setex(floor_key, 300, count)
    return count

class Booking(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self):

        user_id = int(get_jwt_identity())
        data = request.get_json() or {}

        try:
            radius_km = float(data.get("radius_km", 5))
            if radius_km <= 0 or radius_km > 50:
                return {"message": "radius_km must be >0 and <=50"}, 400
        except:
            return {"message": "radius_km must be a number"}, 400

        radius_m = radius_km * 1000

        # Query the database to fetch the user's geographic coordinates (latitude and longitude)
        # from a spatial column (likely a PostGIS POINT type).
        # func.ST_Y(User.current_location): Extracts the Y coordinate → latitude
        # func.ST_X(User.current_location): Extracts the X coordinate → longitude
        #user_coords = (latitude, longitude)

        user_coords = db.session.query(
            func.ST_Y(User.current_location),
            func.ST_X(User.current_location)
        ).filter(User.id == user_id).first()

        if not user_coords or not all(user_coords):
            return {"message": "User location not set"}, 400

        user_lat, user_lng = user_coords

        lat = round(user_lat, 3)
        lng = round(user_lng, 3)

        cache_key = f"user:{user_id}:nearby_lots:{lat}:{lng}:{radius_km}"

        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Create a geographic point for the user and calculate distance to parking lots
        # WKTElement(f"POINT({user_lng} {user_lat})", srid=4326):
        #     - Creates a spatial point using Well-Known Text (WKT) format
        #     - Format: POINT(longitude latitude)
        #     - srid=4326 refers to the WGS84 coordinate system (standard GPS coordinates)
        # user_point: Represents the user's current location as a geometry object
        # func.ST_DistanceSphere(ParkingLot.location_coordinates, user_point):
        #     - PostGIS function that calculates the distance (in meters)
        #       between two geographic points on Earth using a spherical model
        #     - More accurate for real-world distances than simple planar calculations
        # ParkingLot.location_coordinates: A geometry/geography column storing parking lot locations
        # .label("distance"): Assigns the calculated distance a name ("distance") for use in query results
        # Final result: distance_expr represents the computed distance (in meters) between the user and each parking lot

        user_point = WKTElement(f"POINT({user_lng} {user_lat})", srid=4326)

        distance_expr = func.ST_DistanceSphere(
            ParkingLot.location_coordinates, user_point
        ).label("distance")

        # This query retrieves all ACTIVE parking lots that:
        # 1. Have valid (non-null) geographic coordinates
        # 2. Are located within a given radius (radius_m in meters) from the user's location (user_point)
        # It uses PostGIS function ST_DWithin to efficiently filter nearby locations using spatial indexing.
        # It selects a computed distance expression (distance_expr)
        # Output format:
        # The result is a list of tuples, where each tuple contains:
        #     [ (ParkingLot_object, distance_in_meters) , ..... ]
        # Each ParkingLot_object is a full SQLAlchemy model instance, and the distance is a float representing distance from the user in meters.
        lots_with_distance = db.session.query(ParkingLot, distance_expr).filter(
            ParkingLot.location_coordinates.isnot(None),
            ParkingLot.available == AvailableStatus.ACTIVE,
            func.ST_DWithin(ParkingLot.location_coordinates, user_point, radius_m)
        ).all()

        if not lots_with_distance:
            return {"message": "No parking found in this range"}, 404

        user = User.query.get(user_id)
        results = []
        conversion_applied_any = False

        for lot, distance in lots_with_distance:

            total_available_spots = 0

            for f in lot.floors:
                if f.available != AvailableStatus.ACTIVE:
                    continue
                total_available_spots += get_floor_available_spots(f.id)

            if total_available_spots == 0:
                continue

            distance_km = round(distance / 1000, 2)
            # Estimated Time of Arrival with an average speed of 30 km/hr in minutes
            eta_minutes = max(1, round((distance_km / 30) * 60))

            lot_currency = currency.get(lot.country)
            if not lot_currency:
                continue

            converted_price = float(lot.price)
            exchange_rate = 1.0
            final_currency = lot_currency
            conversion_applied = False

            if user.country_code != lot.country:
                user_currency = currency.get(user.country_code)
                if user_currency:
                    exchange_rate = get_exchange_rate(lot_currency, user_currency)
                    converted_price *= exchange_rate
                    final_currency = user_currency
                    conversion_applied = True

            conversion_applied_any |= conversion_applied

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
                "available_spots": total_available_spots,
                "address": lot.full_address
            })

        if not results:
            return {"message": "No available spots in this range"}, 404

        results.sort(key=lambda x: (x["converted_price"], x["distance_km"]))

        response = {
            "radius_km": radius_km,
            "total_results": len(results),
            "parking_lots": results,
            "conversion": conversion_applied_any
        }

        redis_client.setex(cache_key, 30, json.dumps(response))

        return response, 200

    @role_required(UserType.PARKING_USER)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json() or {}

        try:
            lot_id = int(data.get('lot_id'))
            floor_id = int(data.get('floor_id'))
            spot_id = int(data.get('spot_id'))
        except:
            return {"message": "Invalid IDs"}, 400

        active_key = f"user:{user_id}:active_booking"

        if redis_client.get(active_key):
            return {"message": "User already has an active booking"}, 400

        timezone = data.get("timezone", "UTC")
        try:
            _ = ZoneInfo(timezone)
        except:
            timezone = "UTC"
        
        # isoformat is a method in Python used with date and datetime objects to convert them into a string representation in the ISO 8601 standard.
        #ISO 8601 format is the international standard for date and time representation:
        # Date: YYYY-MM-DD
        # Date + Time: YYYY-MM-DDTHH:MM:SS
        # With timezone: YYYY-MM-DDTHH:MM:SS+00:00

        parking_timestamp = None
        if data.get("parking_timestamp"):
            try:
                parking_timestamp = datetime.fromisoformat(data.get("parking_timestamp"))
            except:
                return {"message": "Invalid parking_timestamp format"}, 400

        leaving_timestamp = None
        if data.get("leaving_timestamp"):
            try:
                leaving_timestamp = datetime.fromisoformat(data.get("leaving_timestamp"))
            except:
                return {"message": "Invalid leaving_timestamp format"}, 400

        if parking_timestamp and leaving_timestamp and leaving_timestamp <= parking_timestamp:
            return {"message": "leaving_timestamp must be after parking_timestamp"}, 400

        try:
            with db.session.begin():

                lot = ParkingLot.query.filter_by(
                    id=lot_id,
                    available=AvailableStatus.ACTIVE
                ).first()
                if not lot:
                    return {"message": "Lot not found"}, 404

                floor = Floor.query.filter_by(
                    parking_lot_id=lot_id,
                    id=floor_id,
                    available=AvailableStatus.ACTIVE
                ).first()
                if not floor:
                    return {"message": "Floor not found"}, 404

                floor_key = f"floor:{floor.id}:available_spots"
                available_spots = get_floor_available_spots(floor.id)

                if available_spots <= 0:
                    return {"message": "No spots available"}, 400

                spot = db.session.execute(
                    select(ParkingSpot)
                    .where(
                        ParkingSpot.id == spot_id,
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

                lot_currency = currency.get(lot.country)
                final_currency = lot_currency
                cost_per_unit = float(lot.price)
                exchange_rate = 1.0

                if user.country_code != lot.country:
                    user_currency = currency.get(user.country_code)
                    if user_currency:
                        exchange_rate = get_exchange_rate(lot_currency, user_currency)
                        cost_per_unit *= exchange_rate
                        final_currency = user_currency

                reservation = ParkingBooking(
                    spot_id=spot.id,
                    user_id=user.id,
                    cost_per_unit=cost_per_unit,
                    parking_timezone=timezone,
                    currency=final_currency,
                    exchange_rate=exchange_rate,
                    parking_timestamp=parking_timestamp,
                    leaving_timestamp=leaving_timestamp
                )

                db.session.add(reservation)

                redis_client.decr(floor_key)

                redis_client.setex(active_key, 3600, reservation.id)

                dashboard_key = f"user:{user_id}:active_dashboard:v1"
                try:
                    redis_client.delete(dashboard_key)
                except:
                    pass

                subject = f"Booking #{reservation.id} Confirmed"
                body = (
                    f"Your parking booking #{reservation.id} is confirmed.\n"
                    f"Spot: {spot.full_spot_id}\n"
                    f"Cost: {round(reservation.cost_per_unit, 2)} {reservation.currency}\n"
                    f"Parking time: {reservation.get_local_parking_timestamp}\n\n"
                    "Thank you for using our parking service!"
                )
                send_email_task.delay(user.email, subject, body)

        except IntegrityError:
            db.session.rollback()
            redis_client.incr(floor_key)
            return {"message": "Spot already booked"}, 409

        except SQLAlchemyError as e:
            db.session.rollback()
            redis_client.incr(floor_key)
            return {"message": "Booking failed", "error": str(e)}, 500

        return {
            "message": "Booking Successful",
            "booking": {
                "booking_id": reservation.id,
                "spot": spot.full_spot_id,
                "cost": round(reservation.cost_per_unit, 2),
                "parking_timestamp": reservation.get_local_parking_timestamp
            }
        }, 200