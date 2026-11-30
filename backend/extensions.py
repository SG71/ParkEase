from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
import redis
from celery import Celery
from flask_mail import Mail

db = SQLAlchemy()
jwt = JWTManager()
cache = Cache()
mail = Mail()


redis_client = None

def init_redis(app):
    global redis_client

    redis_client = redis.Redis(
        host=app.config["CACHE_REDIS_HOST"],
        port=app.config["CACHE_REDIS_PORT"],
        db=app.config["CACHE_REDIS_DB"],
        decode_responses=True
    )

celery = Celery()

def init_celery(app):
    celery.conf.broker_url = app.config["CELERY_BROKER_URL"]
    celery.conf.result_backend = app.config["CELERY_RESULT_BACKEND"]

    celery.conf.update(app.config)

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    return celery

celery.conf.update(
    timezone="UTC",
    beat_schedule={  
        "auto-release-expired-bookings-every-minute": {
            "task": "background_tasks.auto_release_expired_bookings_task",
            "schedule": 60.0,  
        },
        "parking-reminder-every-minute": {
        "task": "background_tasks.send_parking_reminders_task",
        "schedule": 60.0 
        },
    },
)
