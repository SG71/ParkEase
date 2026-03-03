from flask_restful import Resource
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

class TokenRefresh(Resource):

    @jwt_required(refresh=True)
    def post(self):
        current_user_id = get_jwt_identity()
        claims = get_jwt()

        new_access_token = create_access_token(identity=current_user_id, additional_claims={"role" : claims.get("role")})

        return {
            "access_token": new_access_token
        }, 200