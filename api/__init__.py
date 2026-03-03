from flask_restful import Api
from auth import userlogin, registration, adminlogin, logoutcurrent, logoutrefresh
from dashboard.userdashboard import booking, release, releasedrecord, userdashboard
from dashboard.admindashboard import admindashboard, searchuser, viewusers
from tokenauth import protected, refresh

def init_api(app):
    api = Api(app)

    # Auth routes
    api.add_resource(userlogin, "/userlogin")
    api.add_resource(adminlogin, "/adminlogin")
    api.add_resource(refresh, "/refresh")
    api.add_resource(logoutcurrent, "/logoutcurrent")
    api.add_resource(logoutrefresh, "/logoutrefresh")
    api.add_resource(booking, "/booking")
    api.add_resource(registration, "/registration")
    api.add_resource(userdashboard, "/userdashboard")
    api.add_resource(admindashboard, "/admindashboard")
    api.add_resource(release, "/release")
    api.add_resource(viewusers, "/allusers")
    api.add_resource(releasedrecord, "/releasespot")
    api.add_resource(searchuser, "/seatchuser")
    
    # Protected routes
    api.add_resource(protected, "/protected")

    return api
