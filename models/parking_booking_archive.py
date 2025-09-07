from sqlalchemy.sql import func
from models.model import db

class ParkingBookingArchive(db.Model):
    __tablename__ = 'parking_booking_archive'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    spot_id = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    parking_timestamp = db.Column(
        db.DateTime,
        server_default=func.datetime('now', 'localtime'),
        nullable=False
    )
    leaving_timestamp = db.Column(db.DateTime, nullable=True)
    parking_cost_per_unit_time = db.Column(db.Float, nullable=False)