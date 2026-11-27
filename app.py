import os
from dotenv import load_dotenv

load_dotenv()

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from extensions import db, jwt, init_celery, init_redis, mail
import extensions 
from api import init_api
from config import Config
from commands import create_admin, seed_demo
from models import User, ParkingLot, ParkingSpot, Floor, ParkingBooking, Admin

app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)
jwt.init_app(app)

mail.init_app(app)

init_redis(app)
init_celery(app)

CORS(app,
     origins=[
         app.config["FRONTEND_ORIGIN"],
         "http://localhost:5173",
         "http://127.0.0.1:5173",
     ],
     allow_headers=["Content-Type", "Authorization"],
     supports_credentials=True)

init_api(app)

app.cli.add_command(create_admin)
app.cli.add_command(seed_demo)

if __name__ == "__main__":
    app.run(
        debug=app.config.get("DEBUG", True),
        port=app.config.get("PORT", 5000)
    )


@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]

    if extensions.redis_client is None:
        return False

    token = extensions.redis_client.get(f"blacklist:{jti}")
    return token is not None