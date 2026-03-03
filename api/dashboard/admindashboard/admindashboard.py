from flask_restful import Resource
from rolecheck import role_required
from models.user_type import UserType

class AdminDashboard(Resource):
    
    @role_required(UserType.ADMIN)
    def get(self):
        
        return {"message" : "Admin Login Approved"}, 200
    

