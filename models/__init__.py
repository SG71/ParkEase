from .model import db
from .user import User
from .parking_lot import ParkingLot
from .parking_spot import ParkingSpot
from .reserve_parking_spot import ReserveParkingSpot
from .parking_booking_archive import ParkingBookingArchive
from .admin import Admin

__all__ = [
    "db",
    "User",
    "ParkingLot",
    "ParkingSpot",
    "ReserveParkingSpot",
    "ParkingBookingArchive",
    "Admin",
]
