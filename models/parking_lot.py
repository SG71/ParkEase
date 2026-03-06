from models.model import db
from geoalchemy2 import Geography
from sqlalchemy import Index

class ParkingLot(db.Model):
    __tablename__ = 'parking_lot'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    location_name = db.Column(db.String, nullable=False)
    price = db.Column(db.Float, nullable=False)
    country = db.Column(db.String(2), nullable=False)
    city = db.Column(db.String, nullable=False)
    state = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    pincode = db.Column(db.String, nullable=False)
    floors = db.relationship('Floor', backref='parking_lot', cascade="all, delete", lazy=True)
    location_coordinates = db.Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    __table_args__ = (
        Index('idx_lot_location', 'location_coordinates', postgresql_using='gist'),
    )

    @property
    def full_address(self):
        return f"{self.location_name}, {self.address}, {self.city}, {self.state}, {self.country}, {self.pincode}"
