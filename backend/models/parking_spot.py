from extensions import db
from models.booking_status import BookingStatus
from models.available_status import AvailableStatus
from sqlalchemy import Enum

def enum_values(enum_cls):
    return [e.value for e in enum_cls]

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    floor_id = db.Column(
        db.Integer,
        db.ForeignKey('floor.id', ondelete='CASCADE'),
        nullable=False
    )
    spot_id = db.Column(db.Integer, nullable=False)
    status = db.Column(
        Enum(
            BookingStatus,
            name="booking_status",
            values_callable=enum_values
        ),
        nullable=False,
        default=BookingStatus.SPOT_AVAILABLE
    )

    available = db.Column(
        Enum(
            AvailableStatus,
            name="available_status",
            values_callable=enum_values
        ),
        nullable=False,
        default=AvailableStatus.ACTIVE
    )

    __table_args__ = (
        db.UniqueConstraint('floor_id', 'spot_id', name='unique_spot_per_floor'),
    )

    @property
    def full_spot_id(self):
        return f"{self.floor.label}-{self.spot_id}"