from flask_restful import Resource
from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
)
from werkzeug.security import check_password_hash
from models import User, Admin

class UserLogin(Resource):
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "Missing JSON data"}, 400

        email = data.get('email', '').strip()
        password = data.get('password', '').strip()

        if not email or not password:
            return {"message": "Email and password required"}, 400

        user = User.query.filter_by(email=email).first()

        if not user:
            return {"message": "Invalid email or password"}, 401

        if not check_password_hash(user.password, password):
            return {"message": "Invalid email or password"}, 401

        # Create tokens
        access_token = create_access_token(identity=str(user.id), additional_claims={"role": "user"})

        refresh_token = create_refresh_token(identity=str(user.id), additional_claims={"role": "user"})

        return {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token
        }, 200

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
        
        access_token = create_access_token(identity=str(admin.id), additional_claims={"role": "admin"})
        refresh_token = create_refresh_token(identity=str(admin.id), additional_claims={"role": "admin"})

        return {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token
        }, 200

    
        
