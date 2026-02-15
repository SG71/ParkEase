from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt
from extensions import BLACKLIST

class LogoutCurrent(Resource):
    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        BLACKLIST.add(jti)
        return {"message": "Access token successfully logged out"}, 200

class LogoutRefresh(Resource):
    @jwt_required(refresh=True)
    def post(self):
        jti = get_jwt()["jti"]
        BLACKLIST.add(jti)
        return {"message": "Refresh token successfully logged out"}, 200
