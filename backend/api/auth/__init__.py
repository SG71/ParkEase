from flask import Blueprint
from flask_restful import Api

from .adminlogin import AdminLogin
from .logoutcurrent import LogoutCurrent
from .userlogin import UserLogin
from .registration import Registration
from .logoutrefresh import LogoutRefresh

auth_bp = Blueprint("auth", __name__)
api = Api(auth_bp)

api.add_resource(UserLogin, "/userlogin")
api.add_resource(AdminLogin, "/adminlogin")
api.add_resource(Registration, "/registration")
api.add_resource(LogoutCurrent, "/logoutcurrent")
api.add_resource(LogoutRefresh, "/logoutrefresh")