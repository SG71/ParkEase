from flask_restful import Resource
from rolecheck.role_required import role_required
from models import ParkingLot, UserType, db
from flask_jwt_extended import get_jwt_identity
from flask import request

class UpdatePrice(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def post(self):

        user_id = int(get_jwt_identity())
        data = request.get_json()

        lot_id = data.get('lot_id')
        new_price = data.get('new_price')

        if lot_id is None or new_price is None:
            return {"message": "Lot ID and new price are required"}, 400

        try:
            lot_id = int(lot_id)
        except ValueError:
            return {"message": "Lot ID must be an integer"}, 400

        try:
            new_price = float(new_price)
        except ValueError:
            return {"message": "New price must be a number"}, 400

        if lot_id <= 0:
            return {"message": "Lot ID is invalid"}, 400

        if new_price <= 0:
            return {"message": "New price must be positive"}, 400

        lot = ParkingLot.query.get(lot_id)

        if not lot:
            return {"message": "Parking lot not found"}, 404

        if lot.user_id != user_id:
            return {"message": "Unauthorized access"}, 403

        if lot.price == new_price:
            return {"message": "Price already set to this value"}, 409

        try:

            lot.price = new_price
            db.session.commit()

        except Exception as e:

            db.session.rollback()
            return {"message": "Error occurred",
                    "error" : e}, 500

        return {"message": "Price updated successfully"}, 200