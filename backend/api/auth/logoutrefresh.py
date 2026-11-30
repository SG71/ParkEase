from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt
from extensions import redis_client

class LogoutRefresh(Resource):
    @jwt_required(refresh=True)
    def post(self):
        jti = get_jwt()["jti"]
        redis_client.setex(f"blacklist:{jti}", 3600, "true")
        
        return {"message": "Refresh token successfully logged out"}, 200
