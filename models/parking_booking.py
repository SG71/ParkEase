from models.model import db
from sqlalchemy.sql import func
from models.booking_status import BookingStatus
from sqlalchemy import Enum
from zoneinfo import ZoneInfo

class ParkingBooking(db.Model):
    __tablename__ = 'parking_booking'

    id = db.Column(db.Integer, primary_key=True)

    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)

    user_id = db.Column( db.Integer, db.ForeignKey('user.id'), nullable=False)

    parking_timestamp = db.Column(db.DateTime(timezone=True), server_default=func.now(), nullable=False)

    parking_timezone = db.Column(db.String(64), nullable=False, default="UTC")

    leaving_timestamp = db.Column(db.DateTime(timezone=True), nullable=True)

    cost_per_unit = db.Column(db.Numeric(10,2), nullable=False)

    status = db.Column(Enum(BookingStatus, name="booking_status_enum"), nullable=False, default=BookingStatus.BOOKING_ACTIVE)

    spot = db.relationship('ParkingSpot')
    user = db.relationship('User')

    @property
    def get_local_parking_timestamp(self):
        if self.parking_timestamp:
            return self.parking_timestamp.astimezone(
                ZoneInfo(self.parking_timezone)
            ).strftime("%Y-%m-%d %H:%M:%S")
        return None
    
    @property
    def get_local_leaving_timestamp(self):
        if self.leaving_timestamp:
            return self.leaving_timestamp.astimezone(
                ZoneInfo(self.parking_timezone)
            ).strftime("%Y-%m-%d %H:%M:%S")
        return None
    
    @property
    def get_total_hour(self):
        if self.total_hour:
            return self.total_hour.total_seconds() / 3600
        return None
    
    @property
    def get_lot_name(self):
        if self.spot and self.spot.floor and self.spot.floor.parking_lot:
            return self.spot.floor.parking_lot.location_name
        return None
    
    @property
    def get_total_hour(self):
        if self.leaving_timestamp:
            delta = self.leaving_timestamp - self.parking_timestamp
            return delta.total_seconds() / 3600
        return None

    @property
    def get_total_cost(self):
        if self.total_hour is not None:
            return float(self.total_hour) * float(self.cost_per_unit) * 1.05
        return None
