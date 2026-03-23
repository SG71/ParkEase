import os
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from dotenv import load_dotenv
from extensions import db, jwt, init_celery, init_redis, mail
from extensions import redis_client
from api import init_api
from config import Config
from commands import create_admin
from models import User, ParkingLot, ParkingSpot, Floor, ParkingBooking, Admin

load_dotenv()

app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)
jwt.init_app(app)

mail.init_app(app)

init_redis(app)
init_celery(app)

CORS(app)

init_api(app)

app.cli.add_command(create_admin)

if __name__ == "__main__":
    app.run(
        debug=app.config.get("DEBUG", True),
        port=app.config.get("PORT", 8000)
    )


@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]
    token = redis_client.get(f"blacklist:{jti}")
    return token is not None