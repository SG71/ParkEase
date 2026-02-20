from flask_restful import Api
from .login import UserLogin, AdminLogin
from .refresh import TokenRefresh
from .protected import ProtectedRoute
from .logout import LogoutCurrent, LogoutRefresh
from .booking import Booking
from .registration import Registration
from .dashboard import AdminDashboard, UserDashboard
from .release import Release
from .viewusers import AllUsers

def init_api(app):
    api = Api(app)

    # Auth routes
    api.add_resource(UserLogin, "/login")
    api.add_resource(AdminLogin, "/adminlogin")
    api.add_resource(TokenRefresh, "/refresh")
    api.add_resource(LogoutCurrent, "/logoutcurrent")
    api.add_resource(LogoutRefresh, "/logoutrefresh")
    api.add_resource(Booking, "/booking")
    api.add_resource(Registration, "/registration")
    api.add_resource(UserDashboard, "/userdashboard")
    api.add_resource(AdminDashboard, "/admindashboard")
    api.add_resource(Release, "/release")
    api.add_resource(AllUsers, "/allusers")
    
    # Protected routes
    api.add_resource(ProtectedRoute, "/protected")

    return api
