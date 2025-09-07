from flask import Flask
from flask_migrate import Migrate
import os
from controllers import register_blueprints
from config import Config
from models import db, User, ParkingLot, Admin, ParkingSpot, ReserveParkingSpot, ParkingBookingArchive
from commands import commands as custom_commands

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')

app = Flask(__name__, instance_path=INSTANCE_DIR)
app.config.from_object(Config)

app.secret_key = app.config.get("SECRET_KEY", os.urandom(24))

db.init_app(app)
migrate = Migrate(app, db)

register_blueprints(app)
app.cli.add_command(custom_commands)

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", True), port=app.config.get("PORT", 8000))
