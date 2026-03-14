from flask import Blueprint
from flask_restful import Api

from .merchantdashboard import MerchantDashboard
from .createlot import CreateLot
from .updateprice import UpdatePrice
from .addfloor import AddFloor

merchantdashboard_bp = Blueprint("merchantdashboard", __name__)
api = Api(merchantdashboard_bp)

api.add_resource(MerchantDashboard, "/merchantdashboard")
api.add_resource(CreateLot, "/createlot")
api.add_resource(UpdatePrice, "/updateprice")
api.add_resource(AddFloor, "/addfloor")