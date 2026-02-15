from flask_restful import Api
from .login import UserLogin, AdminLogin, TokenRefresh
from .protected import ProtectedRoute
from .logout import LogoutCurrent, LogoutRefresh

def init_api(app):
    api = Api(app)

    # Auth routes
    api.add_resource(UserLogin, "/login")
    api.add_resource(AdminLogin, "/adminlogin")
    api.add_resource(TokenRefresh, "/refresh")
    api.add_resource(LogoutCurrent, "/logoutcurrent")
    api.add_resource(LogoutRefresh, "/logoutrefresh")

    # Protected routes
    api.add_resource(ProtectedRoute, "/protected")

    return api
