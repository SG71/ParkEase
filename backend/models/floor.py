from extensions import db
from models.available_status import AvailableStatus
from sqlalchemy import Enum

def enum_values(enum_cls):
    return [e.value for e in enum_cls]

class Floor(db.Model):
    __tablename__ = 'floor'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    parking_lot_id = db.Column(
        db.Integer,
        db.ForeignKey('parking_lot.id', ondelete='CASCADE'),
        nullable=False
    )
    floor_id = db.Column(db.Integer, nullable=False)  

    spots = db.relationship('ParkingSpot', backref='floor', cascade="all, delete-orphan", lazy=True)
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
        db.UniqueConstraint('parking_lot_id', 'floor_id', name='unique_floor_per_lot'),
    )

    @property
    def label(self):
        if self.floor_id < 0:
            return f"B{abs(self.floor_id)}"
        elif self.floor_id == 0:
            return "G"
        return f"F{self.floor_id}"
    
    @property
    def total_spot_count(self):
        return len(self.spots)
