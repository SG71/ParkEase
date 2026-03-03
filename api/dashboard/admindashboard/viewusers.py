from flask_restful import Resource
from models import User
from schemas.viewuser import UserData
from rolecheck import role_required
from models.user_type import UserType

class AllUsers(Resource):

    schema = UserData(many = True)

    @role_required(UserType.ADMIN)
    def get(self):
        
        records = User.query.all()

        return {
            "message": "Admin Login Approved",
            "user_details": self.schema.dump(records)
        }, 200
