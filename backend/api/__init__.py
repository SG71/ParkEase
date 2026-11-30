def init_api(app):
    from .auth import auth_bp
    from .dashboard import userdashboard_bp, admindashboard_bp, merchantdashboard_bp
    from .tokenauth import tokenauth_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(userdashboard_bp, url_prefix="/user")
    app.register_blueprint(admindashboard_bp, url_prefix="/admin")
    app.register_blueprint(merchantdashboard_bp, url_prefix="/merchant")
    app.register_blueprint(tokenauth_bp, url_prefix="/token")

    return app