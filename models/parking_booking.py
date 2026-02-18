from models.model import db
from sqlalchemy.sql import func

class ParkingBooking(db.Model):
    __tablename__ = 'parking_booking'

    id = db.Column(db.Integer, primary_key=True)

    spot_id = db.Column(
        db.Integer,
        db.ForeignKey('parking_spot.id'),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    parking_timestamp = db.Column(
        db.DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    parking_timezone = db.Column(db.String(64), nullable=False, default="UTC")

    leaving_timestamp = db.Column(db.DateTime, nullable=True)

    cost_per_unit = db.Column(db.Numeric(10,2), nullable=False)
    total_cost = db.Column(db.Numeric(10,2), nullable=True)

    status = db.Column(db.String, default='ACTIVE')

    spot = db.relationship('ParkingSpot')
    user = db.relationship('User')
