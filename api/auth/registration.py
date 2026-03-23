from flask_restful import Resource
from flask import request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from geoalchemy2.elements import WKTElement
from geopy.geocoders import Nominatim
from datetime import datetime
from zoneinfo import ZoneInfo
from models import db, User
from schemas import UserSchema

geolocator = Nominatim(user_agent="parking_app")

class Registration(Resource):
    def post(self):
        data = request.get_json()
        schema = UserSchema(context={"country": data.get("country")})

        try:
            user = schema.load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        if User.query.filter_by(email=user.email).first():
            return {"message": "Email already exists"}, 409

        if User.query.filter_by(phone_no=user.phone_no).first():
            return {"message": "Phone already exists"}, 409

        user.password = generate_password_hash(user.password)

        try:
            if user.location_permission_granted is True:
                lat = data.get("latitude")
                lng = data.get("longitude")

                point_wkt = WKTElement(f"POINT({lng} {lat})", srid=4326)

            else:
                search_query = f"{user.city}, {user.state}, {user.country}"
                geo_res = geolocator.geocode(search_query)

                if not geo_res:
                    return {"message": "Unable to determine location from address"}, 422

                point_wkt = WKTElement(
                    f"POINT({geo_res.longitude} {geo_res.latitude})",
                    srid=4326
                )

            user.current_location = point_wkt
            user.last_location_update = datetime.now(ZoneInfo("UTC"))

            db.session.add(user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            return {"message": "Duplicate email or phone"}, 409

        except Exception:
            db.session.rollback()
            return {"message": "Something went wrong"}, 500

        return {
            "message": "Registration successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "role": user.user_type.name
            }
        }, 201