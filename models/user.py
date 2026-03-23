from models.model import db
from geoalchemy2 import Geography
from sqlalchemy import Index, Enum
from models.user_type import UserType
from geopy.geocoders import Nominatim

geolocator = Nominatim(user_agent="parking_app")

class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    phone_no = db.Column(db.String(20), unique=True, nullable=False)
    country = db.Column(db.String(2), nullable=False)  
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(128), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    current_location = db.Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    location_permission_granted = db.Column(db.Boolean, default=None)
    last_location_update = db.Column(db.DateTime, nullable=True)
    user_type = db.Column(Enum(UserType, name="user_type_enum"), nullable=False)
    parking_lots = db.relationship("ParkingLot", backref="owner", lazy=True, cascade="all, delete")

    __table_args__ = (
        db.UniqueConstraint('email', 'phone_no', name='unique_user'),
        Index('idx_user_location', 'current_location', postgresql_using='gist')
    )


