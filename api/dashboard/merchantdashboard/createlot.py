from flask_restful import Resource
from rolecheck.role_required import role_required
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import ParkingLot, Floor, ParkingSpot, db, UserType
import pycountry
import re
from filehandling import postal_patterns
from geoalchemy2.elements import WKTElement
from geopy.geocoders import Nominatim
from sqlalchemy.exc import IntegrityError

geolocator = Nominatim(user_agent="parking_app")

class CreateLot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())

        data = request.get_json()

        country = data.get('country', '').strip()
        state = data.get('state', '').strip().lower()
        city = data.get('city', '').strip().lower()
        address = data.get('address', '').strip().lower()
        pincode = data.get('pincode', '').strip()
        location_name = data.get('location_name', '').strip()
        price = data.get('price', '').strip()
        floors = data.get('floor', [])
        lat = data.get('latitude')
        long = data.get('longitude')

        if not all([country, state, city, address, pincode, location_name, price]):
            return {"message": "All fields are required"}, 400

        if not isinstance(floors, list) or len(floors) == 0:
            return {"message": "Floors data is required"}, 400

        # Checking country code
        try:
            country_ = pycountry.countries.search_fuzzy(country)[0]
            country_code = country_.alpha_2
        except LookupError:
            return {"message": "Invalid country name"}, 422
        
        # Pinocde Validation
        if not self.validate_postal_code(pincode, country):
            return {"message": "Invalid postal code for selected country"}, 422

        # Geocoding validation 
        point_wkt = None
        geo_city = city
        geo_state = state

        try:
            if lat and lng:
                # GPS Flow
                try:
                    lat = float(lat)
                    lng = float(lng)
                    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
                        return {"message": "Invalid latitude/longitude range"}, 422
                except ValueError:
                    return {"message": "Latitude and longitude must be numbers"}, 422

                # Reverse geocode to check country
                geo_res = geolocator.reverse(f"{lat}, {lng}", addressdetails=True)
                if not geo_res:
                    return {"message": "Unable to verify GPS location"}, 422

                address_details = geo_res.raw.get("address", {})
                gps_country = address_details.get("country_code", "").upper()
                geo_city = (
                    address_details.get("city")
                    or address_details.get("town")
                    or address_details.get("village")
                    or geo_city
                )
                geo_state = address_details.get("state", geo_state)

                # GPS Spoofing Check 
                if gps_country != country_code:
                    return {"message": "GPS location does not match selected country"}, 422

                # IP-based country check (basic spoofing prevention)
                ip_country = self.get_country_from_ip(request.remote_addr)
                if ip_country and ip_country != gps_country:
                    return {"message" : "Warning: IP country differs from GPS"}, 422

                point_wkt = WKTElement(f"POINT({lng} {lat})", srid=4326)
            
        except Exception as e:
            return {"message": "Failed to process location"}, 500
        
        lot = ParkingLot.query.filter_by(
            country=country_code,
            state=state,
            city=city,
            address=address,
            pincode=pincode
        ).first()

        if lot:
            return {"message" : "Lot already exists"}, 409
        
        try:
            
            new_lot = ParkingLot(
                country=country_code,
                state=state.lower(),
                city=city.lower(),
                address=address.lower(),
                pincode=pincode,
                location_name=location_name,
                price=float(price),
                location_coordinates=point_wkt,
                user_id = user_id
            )

            db.session.add(new_lot)
            db.session.flush()

            seen_floor = set()

            for floor_data in floors:

                floor_number = floor_data.get("floor_number")
                total_number_of_spots = floor_data.get("total_number_of_spots")

                if floor_number is None or total_number_of_spots is None:
                    db.session.rollback()
                    return {"message" : "Each floor must have floor_number and total_number_of_spots"}, 400
                
                try:
                    floor_number = int(floor_number)
                    total_spots = int(total_spots)
                except ValueError:
                    return {"message": "floor_number and total_number_of_spots must be integers"}, 422
                
                if floor_number in seen_floor:
                    return {"message" : f"Duplicate floor number {floor_number}"}, 422
                
                seen_floor.add(floor_number)

                if total_spots <= 0:
                    return {"message": "total_number_of_spots must be greater than 0"}, 422

                new_floor = Floor(
                    parking_lot_id=new_lot.id,
                    floor_id=floor_number
                    )

                db.session.add(new_floor)
                db.session.flush()

                spot_objects = [
                    ParkingSpot(
                        floor_id = new_floor.id,
                        spot_id = i
                    )
                    for i in range(1, total_number_of_spots+1)
                ]

                db.session.bulk_save_objects(spot_objects)
                db.session.commit()
                
        except IntegrityError:
            db.session.rollback()

            return {
                "message": "Duplicate floor number already exists in this parking lot"
            }, 409
        
        except Exception as e:
            db.session.rollback()
            return {"message" : "Something went wrong",
                    "error" : str(e)
                   }

        return {
            "message": "Lot successfully created"
        }, 200
        
    @staticmethod
    def validate_postal_code(pincode, country_name):
        try:
            country = pycountry.countries.search_fuzzy(country_name)[0]
            country_code = country.alpha_2
        except LookupError:
            return False

        pattern = postal_patterns.get(country_code)
        if not pattern:
            return True

        return re.match(pattern, pincode) is not None
        



