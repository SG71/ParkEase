from models.model import db

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'
    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey('floor.id'), nullable=False)
    spot_id = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String, nullable=False, default='A')

    __table_args__ = (
        db.UniqueConstraint('floor_id', 'spot_id', name='unique_spot_per_floor'),
    )

    @property
    def full_spot_id(self):
        return f"{self.floor.floor_id}-{self.spot_id}"