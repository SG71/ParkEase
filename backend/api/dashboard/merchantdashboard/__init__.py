from flask import Blueprint
from flask_restful import Api

from .merchantdashboard import MerchantDashboard
from .createlot import CreateLot
from .updateprice import UpdatePrice
from .addfloor import AddFloor
from .addspots import AddSpots
from .blockfloor import BlockFloor
from .blockspot import BlockSpot
from .blocklot import BlockLot
from .deletefloor import DeleteFloor
from .deletespot import DeleteSpot
from .deletelot import DeleteLot

merchantdashboard_bp = Blueprint("merchantdashboard", __name__)
api = Api(merchantdashboard_bp)

api.add_resource(MerchantDashboard, "/merchantdashboard")
api.add_resource(CreateLot, "/createlot")
api.add_resource(UpdatePrice, "/updateprice")
api.add_resource(AddFloor, "/addfloor")
api.add_resource(AddSpots, "/addspots")
api.add_resource(BlockFloor, "/blockfloor")
api.add_resource(BlockSpot, "/blockspot")
api.add_resource(BlockLot, "/blocklot")
api.add_resource(DeleteFloor, "/deletefloor")
api.add_resource(DeleteSpot, "/deletespot")
api.add_resource(DeleteLot, "/deletelot")
