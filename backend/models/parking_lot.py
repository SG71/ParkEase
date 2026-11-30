from extensions import db
from geoalchemy2 import Geography
from sqlalchemy import Index
from models.available_status import AvailableStatus
from sqlalchemy import Enum
from sqlalchemy import Numeric

def enum_values(enum_cls):
    return [e.value for e in enum_cls]

class ParkingLot(db.Model):
    __tablename__ = 'parking_lot'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    location_name = db.Column(db.String, nullable=False)
    price = db.Column(Numeric(10, 2), nullable=False)
    country = db.Column(db.String(2), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    pincode = db.Column(db.String(20), nullable=False)
    floors = db.relationship('Floor', backref='parking_lot', cascade="all, delete", lazy=True)
    location_coordinates = db.Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True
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
        Index('idx_lot_location', 'location_coordinates', postgresql_using='gist'),
    )

    @property
    def full_address(self):
        return f"{self.location_name}, {self.address}, {self.city}, {self.state}, {self.country}, {self.pincode}"
