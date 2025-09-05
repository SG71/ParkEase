from .login import user_login_bp , admin_login_bp
from .home import home_bp
from .registration import register_bp
from .logout import logout_bp
from .dashboard import admindashboard_bp , userdashboard_bp
from .lotmanagement import lot_bp, create_lot_bp, edit_lot_bp, edit_price_bp, edit_count_bp, delete_lot_bp
from .lotspot import view_lot_bp
from .viewusers import view_user_bp
from .record import archived_parking_record_bp, active_parking_record_bp
from .searchuser import search_user_bp
from .booking import spot_booking_bp
from .releasespot import release_spot_bp
from .userhistory import user_history_bp

def register_blueprints(app):
    app.register_blueprint(user_login_bp)
    app.register_blueprint(admin_login_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(register_bp)
    app.register_blueprint(logout_bp)
    app.register_blueprint(userdashboard_bp)
    app.register_blueprint(admindashboard_bp)
    app.register_blueprint(lot_bp)
    app.register_blueprint(create_lot_bp)
    app.register_blueprint(edit_lot_bp)
    app.register_blueprint(edit_price_bp)
    app.register_blueprint(edit_count_bp)
    app.register_blueprint(delete_lot_bp)
    app.register_blueprint(view_lot_bp)
    app.register_blueprint(view_user_bp)
    app.register_blueprint(archived_parking_record_bp)
    app.register_blueprint(active_parking_record_bp)
    app.register_blueprint(search_user_bp)
    app.register_blueprint(spot_booking_bp)
    app.register_blueprint(release_spot_bp)
    app.register_blueprint(user_history_bp)

