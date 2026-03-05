from flask import Blueprint
from flask_restful import Api

from .admindashboard import AdminDashboard
from .searchuser import SearchUser
from .viewusers import AllUsers

admindashboard_bp = Blueprint("admindashboard", __name__)
api = Api(admindashboard_bp)

api.add_resource(AdminDashboard, "/admindashboard")
api.add_resource(SearchUser, "/searchuser")
api.add_resource(AllUsers, "/viewusers")