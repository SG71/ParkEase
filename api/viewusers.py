from flask_restful import Resource
from flask_jwt_extended import get_jwt, jwt_required
from models import User
from schemas.viewuser import UserData

class AllUsers(Resource):
    schema = UserData(many = True)
    @jwt_required()
    def get(self):
        claims = get_jwt()
        if claims.get("role") != "admin":
            return {"message": "Only Admin Access"}, 403
        
        records = User.query.all()

        return {
            "message": "Admin Login Approved",
            "user_details": self.schema.dump(records)
        }, 200
