from flask import Blueprint
from flask_restful import Api

from .protected import ProtectedRoute
from .refresh import TokenRefresh

tokenauth_bp = Blueprint("tokenauth", __name__)
api = Api(tokenauth_bp)

api.add_resource(ProtectedRoute, "/protected")
api.add_resource(TokenRefresh, "/refresh")