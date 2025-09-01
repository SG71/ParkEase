from .login import user_login_bp , admin_login_bp
from .home import home_bp
from .registration import register_bp

def register_blueprints(app):
    app.register_blueprint(user_login_bp)
    app.register_blueprint(admin_login_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(register_bp)
