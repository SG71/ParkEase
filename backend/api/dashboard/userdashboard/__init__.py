from flask import Blueprint
from flask_restful import Api

from .booking import Booking
from .release import Release
from .releasedrecord import ReleasedRecord
from .userdashboard import UserDashboard
from .extension import ExtendBooking
from .availability import LotFloors, FloorSpots

userdashboard_bp = Blueprint("userdashboard", __name__)
api = Api(userdashboard_bp)

api.add_resource(Booking, "/booking")
api.add_resource(Release, "/release")
api.add_resource(ReleasedRecord, "/releasedrecord")
api.add_resource(UserDashboard, "/userdashboard")
api.add_resource(ExtendBooking, "/extension")
api.add_resource(LotFloors, "/lots/<int:lot_id>/floors")
api.add_resource(FloorSpots, "/lots/<int:lot_id>/floors/<int:floor_id>/spots")
