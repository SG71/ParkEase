from models.model import db

class Floor(db.Model):
    __tablename__ = 'floor'

    id = db.Column(db.Integer, primary_key=True)
    parking_lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    floor_id = db.Column(db.String, nullable=False)  

    spots = db.relationship('ParkingSpot', backref='floor', cascade="all, delete-orphan", lazy=True)

    __table_args__ = (
        db.UniqueConstraint('parking_lot_id', 'floor_id', name='unique_floor_per_lot'),
    )
