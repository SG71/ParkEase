from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity
from rolecheck.role_required import role_required
from models import UserType
    
class MerchantDashboard(Resource):

    @role_required(UserType.PARKING_MERCHANT)
    def get(self):
        
        user_id = int(get_jwt_identity())

        return {
                "message" : "Merchant Login Approved",
                "user id" : user_id
               }, 200
