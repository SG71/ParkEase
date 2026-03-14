import os
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from dotenv import load_dotenv

from extensions import db, jwt, BLACKLIST, cache
from api import init_api
from config import Config
from commands import create_admin
from models import User, ParkingLot, ParkingSpot, Floor, ParkingBooking, Admin
from celery_worker import make_celery

load_dotenv()

app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)
jwt.init_app(app)

cache.init_app(app)
celery = make_celery(app)

CORS(app)

init_api(app)

app.cli.add_command(create_admin)

if __name__ == "__main__":
    app.run(
        debug=app.config.get("DEBUG", True),
        port=app.config.get("PORT", 8000)
    )
