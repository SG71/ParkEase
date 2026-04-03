from flask import Blueprint
from flask_restful import Api

from .admindashboard import AdminDashboard
from .searchuser import SearchUser
from .viewusers import AllUsers
from .searchlot import SearchParkingLot
from .viewlots import AllParkingLots

admindashboard_bp = Blueprint("admindashboard", __name__)
api = Api(admindashboard_bp)

api.add_resource(AdminDashboard, "/admindashboard")
api.add_resource(SearchUser, "/searchuser")
api.add_resource(AllUsers, "/viewusers")
api.add_resource(SearchParkingLot, "/searchlot")
api.add_resource(AllParkingLots, "/lotlist")