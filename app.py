from flask import Flask
import os
from controllers import register_blueprints

# from models.database import init_db

# if __name__ == "__main__":
#     init_db()

app = Flask(__name__)

app.secret_key = os.urandom(24)

register_blueprints(app)

if __name__ == "__main__":
    app.run(debug = True, port = 8000)

