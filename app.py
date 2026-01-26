from flask import Flask
from flask_migrate import Migrate
import os
from controllers import register_blueprints
from config import Config
from models import db
from commands import commands as custom_commands
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

# Load config (includes SECRET_KEY and JWT config)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)

# Register blueprints and CLI commands
register_blueprints(app)
app.cli.add_command(custom_commands)

# Initialize JWT
jwt = JWTManager(app)

if __name__ == "__main__":
    app.run(
        debug=app.config.get("DEBUG", True),
        port=app.config.get("PORT", 8000)
    )
