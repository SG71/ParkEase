from flask_restful import Resource
from flask import request
from sqlalchemy.orm import selectinload
from rolecheck.role_required import role_required
from models import ParkingLot, Floor, UserType
from schemas import LotFilterSchema, Lot
from marshmallow import ValidationError
from extensions import redis_client
import json

class AllParkingLots(Resource):

    @role_required(UserType.ADMIN)
    def get(self):

        filter_schema = LotFilterSchema()
        lots = Lot(many=True)

        try:
            filters = filter_schema.load(request.args)
        except ValidationError as err:
            return {
                "message": "Validation failed",
                "errors": err.messages
        }, 400

        country_code = filters.get("country_code")
        state = filters.get("state")
        city = filters.get("city")

        cache_key = f"lots:{country_code}:{(state or 'any').lower()}:{(city or 'any').lower()}"

        try:
            cache_data = redis_client.get(cache_key)
        except Exception:
            cache_data = None

        if cache_data:
            return json.loads(cache_data), 200

        query = ParkingLot.query.options(
            selectinload(ParkingLot.floors).selectinload(Floor.spots),
            selectinload(ParkingLot.owner)  
        )

        query = query.filter(ParkingLot.country == country_code)

        if state:
            query = query.filter(ParkingLot.state == state.lower())

        if city:
            query = query.filter(ParkingLot.city == city.lower())

        parking_lots = query.all()

        if not parking_lots:
            return {"message": "No parking lots found for given filters"}, 404

        result = {
            "message": "Parking lots retrieved successfully",
            "parking_lots": lots.dump(parking_lots),
        }

        TTL = 120

        try:
            redis_client.setex(cache_key, TTL, json.dumps(result))
        except Exception:
            pass

        return result, 200