from flask_restful import Resource
from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
)
from werkzeug.security import check_password_hash
from models import User
from datetime import datetime
from geoalchemy2.elements import WKTElement
from geoalchemy2.shape import to_shape
from models import db


class UserLogin(Resource):

    def post(self):

        data = request.get_json()

        if not data:
            return {
                "message": "Missing JSON data"
            }, 400

        email = data.get("email", "").strip()
        password = data.get("password", "").strip()

        lat = data.get("latitude")
        lng = data.get("longitude")

        if not email or not password:
            return {
                "message": (
                    "Email and password required"
                )
            }, 400

        user = User.query.filter_by(
            email=email
        ).first()

        if not user:
            return {
                "message": (
                    "Invalid email or password"
                )
            }, 401

        if not check_password_hash(
            user.password,
            password,
        ):
            return {
                "message": (
                    "Invalid email or password"
                )
            }, 401

        if (
            user.location_permission_granted
            and lat is not None
            and lng is not None
        ):

            try:

                user.current_location = WKTElement(
                    f"POINT({lng} {lat})",
                    srid=4326,
                )

                user.last_location_update = (
                    datetime.utcnow()
                )

                db.session.commit()

            except Exception as e:

                db.session.rollback()

                print(
                    "Failed to update "
                    f"login location: {e}"
                )

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "role": (
                    user.user_type.value
                    if hasattr(
                        user.user_type,
                        "value",
                    )
                    else str(user.user_type)
                )
            },
        )

        refresh_token = create_refresh_token(
            identity=str(user.id),
            additional_claims={
                "role": (
                    user.user_type.value
                    if hasattr(
                        user.user_type,
                        "value",
                    )
                    else str(user.user_type)
                )
            },
        )

        current_location = None

        if user.current_location:

            try:

                location = to_shape(
                    user.current_location
                )

                current_location = {
                    "latitude": location.y,
                    "longitude": location.x,
                }

            except Exception:
                current_location = None

        return {
            "message": "Login successful",

            "access_token": access_token,

            "refresh_token": refresh_token,

            "location_updated": bool(
                user.location_permission_granted
                and lat is not None
                and lng is not None
            ),

            "current_location": current_location,

            "user": {
                "id": user.id,

                "name": user.name,

                "role": (
                    user.user_type.value
                    if hasattr(
                        user.user_type,
                        "value",
                    )
                    else str(user.user_type)
                ),
            },
        }, 200