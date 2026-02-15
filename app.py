import os
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from dotenv import load_dotenv

from extensions import db, jwt, BLACKLIST
from api import init_api
from config import Config
from commands import custom_commands

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Load configuration
app.config.from_object(Config)

# Initialize extensions that depend on app/config
db.init_app(app)
migrate = Migrate(app, db)
jwt.init_app(app)

# Apply CORS (before registering routes)
CORS(app)

# Register API routes (UserLogin, AdminLogin, TokenRefresh, ProtectedRoute)
init_api(app)

# Register CLI commands (optional)
app.cli.add_command(custom_commands)

if __name__ == "__main__":
    app.run(
        debug=app.config.get("DEBUG", True),
        port=app.config.get("PORT", 8000)
    )
