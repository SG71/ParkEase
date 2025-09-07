from sqlalchemy.sql import func
from models.model import db

class ReserveParkingSpot(db.Model):
    __tablename__ = 'reserve_parking_spot'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    spot_id = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    parking_timestamp = db.Column(
        db.DateTime,
        server_default=func.datetime('now', 'localtime'),
        nullable=False
    )

    parking_cost_per_unit_time = db.Column(db.Float, nullable=False)