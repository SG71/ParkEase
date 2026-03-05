from flask_restful import Resource
from rolecheck.role_required import role_required
from models import UserType

class AdminDashboard(Resource):
    
    @role_required(UserType.ADMIN)
    def get(self):
        
        return {"message" : "Admin Login Approved"}, 200
    

