from flask_restful import Resource
from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
)
from models import Admin
from models.user_type import UserType

class AdminLogin(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON data"}, 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return {"message": "Username and password required"}, 400

        admin = Admin.query.filter_by(username=username, password=password).first()

        if not admin:
            return {"message": "Invalid username or password"}, 401
        
        access_token = create_access_token(identity=str(admin.id), additional_claims={"role": UserType.ADMIN.value})
        refresh_token = create_refresh_token(identity=str(admin.id), additional_claims={"role": UserType.ADMIN.value})

        return {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "role": UserType.ADMIN.value
            }
        }, 200

    
        
