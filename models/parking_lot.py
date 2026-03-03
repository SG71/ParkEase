from models.model import db
from geoalchemy2 import Geography, WKTElement
import requests
from sqlalchemy import event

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

    @property
    def full_address(self):
        return f"{self.location_name}, {self.address}, {self.city}, {self.state}, {self.country}, {self.pincode}"

    def geocode_address(self):
        add = self.full_address
        url = "https://nominatim.openstreetmap.org/search"

        params = {
            "q": add,
            "format": "json",
            "limit": 1
        }

        headers = {
            "User-Agent": "parking-app/1.0"
        }

        try:
            response = requests.get(url, params=params, headers=headers, timeout=5)
            response.raise_for_status()
            data = response.json()

            if data:
                lat = float(data[0]["lat"])
                lng = float(data[0]["lon"])
                return lat, lng

        except requests.RequestException:
            pass

        return None, None
    
@event.listens_for(ParkingLot, "before_insert")
def set_location_coordinates(mapper, connection, target):
    lat, lng = target.geocode_address()
    if lat is not None and lng is not None:
        target.location_coordinates = WKTElement(f"POINT({lng} {lat})", srid=4326)
