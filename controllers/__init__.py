from .login import user_login_bp , admin_login_bp
from .home import home_bp
from .registration import register_bp
from .logout import logout_bp
from .dashboard import admindashboard_bp , userdashboard_bp

def register_blueprints(app):
    app.register_blueprint(user_login_bp)
    app.register_blueprint(admin_login_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(register_bp)
    app.register_blueprint(logout_bp)
    app.register_blueprint(userdashboard_bp)
    app.register_blueprint(admindashboard_bp)
