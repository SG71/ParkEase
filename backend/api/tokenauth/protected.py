from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

class ProtectedRoute(Resource):

    @jwt_required()
    def get(self):
        claims = get_jwt()
        current_user_id = get_jwt_identity()

        return {
            "message": "Access granted",
            "user_id": current_user_id,
            "role" : claims.get("role")
        }, 200
