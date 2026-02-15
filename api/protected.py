from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity

class ProtectedRoute(Resource):

    @jwt_required()
    def get(self):
        current_user_id = get_jwt_identity()

        return {
            "message": "Access granted",
            "user_id": current_user_id
        }, 200
