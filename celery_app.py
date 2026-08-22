from app import app
from extensions import celery

# this imports app.py
# app.py already calls init_celery(app)

app.app_context().push()