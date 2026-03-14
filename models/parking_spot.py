from models.model import db
from models.booking_status import BookingStatus
from models.available_status import AvailableStatus
from sqlalchemy import Enum

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'
    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey('floor.id'), nullable=False)
    spot_id = db.Column(db.Integer, nullable=False)
    status = db.Column(Enum(BookingStatus, name="spot_booking_status"), nullable=False, default=BookingStatus.SPOT_AVAILABLE)
    available = db.Column(Enum(AvailableStatus, name="spot_available"), nullable=False, default=AvailableStatus.ACTIVE)

    __table_args__ = (
        db.UniqueConstraint('floor_id', 'spot_id', name='unique_spot_per_floor'),
        db.UniqueConstraint('spot_id', 'status', name='unique_active_booking_per_spot'),
    )

    @property
    def full_spot_id(self):
        return f"{self.floor.label}-{self.spot_id}"