from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from rolecheck.role_required import role_required
from sqlalchemy.orm import selectinload
from models import Floor, ParkingLot, UserType
from schemas import Lot
    
class MerchantDashboard(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def get(self):
        user_id = int(get_jwt_identity())
        lots = (
            ParkingLot.query.options(
                selectinload(ParkingLot.floors).selectinload(Floor.spots)
            )
            .filter_by(user_id=user_id)
            .order_by(ParkingLot.id.desc())
            .all()
        )

        return {
            "message": "Merchant dashboard loaded",
            "user_id": user_id,
            "parking_lots": Lot(many=True).dump(lots)
        }, 200
