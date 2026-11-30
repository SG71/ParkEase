from flask_restful import Resource
from rolecheck.role_required import role_required
from flask_jwt_extended import get_jwt_identity
from flask import request
from models import db, UserType, ParkingLot
from geopy.geocoders import Nominatim
from sqlalchemy.exc import IntegrityError
from marshmallow import ValidationError
from schemas import LotSchema
from sqlalchemy import func

geolocator = Nominatim(user_agent="parking_app")

class CreateLot(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):
        
        schema = LotSchema(context={"country": request.json.get("country")})

        try:
            lot = schema.load(request.get_json())
        except ValidationError as err:
            return {"errors": err.messages}, 422

        lot.user_id = int(get_jwt_identity())

        existing_lot = db.session.query(ParkingLot).filter(
            func.ST_DWithin(
                ParkingLot.location_coordinates,
                lot.location_coordinates,
                50
            )
        ).first()

        if existing_lot:
            return {"message": "A parking lot already exists at this location"}, 409

        try:
            db.session.add(lot)
            db.session.commit()
            
        except IntegrityError:
            db.session.rollback()
            return {"message": "Duplicate data exists"}, 409

        return {"message": "Lot created successfully"}, 201
        



