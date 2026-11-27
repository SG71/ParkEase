from flask_restful import Resource
from sqlalchemy import func

from models import (
    AvailableStatus,
    BookingStatus,
    Floor,
    ParkingLot,
    ParkingSpot,
    UserType,
    db,
)
from rolecheck.role_required import role_required


class LotFloors(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self, lot_id):
        lot = ParkingLot.query.filter_by(
            id=lot_id,
            available=AvailableStatus.ACTIVE
        ).first()
        if not lot:
            return {"message": "Parking lot not found"}, 404

        floors = Floor.query.filter_by(
            parking_lot_id=lot.id,
            available=AvailableStatus.ACTIVE
        ).order_by(Floor.floor_id).all()

        return {
            "floors": [
                {
                    "floor_id": floor.id,
                    "floor_number": floor.floor_id,
                    "available_spots": db.session.query(
                        func.count(ParkingSpot.id)
                    ).filter(
                        ParkingSpot.floor_id == floor.id,
                        ParkingSpot.available == AvailableStatus.ACTIVE,
                        ParkingSpot.status == BookingStatus.SPOT_AVAILABLE
                    ).scalar()
                }
                for floor in floors
            ]
        }, 200


class FloorSpots(Resource):

    @role_required(UserType.PARKING_USER)
    def get(self, lot_id, floor_id):
        floor = Floor.query.join(ParkingLot).filter(
            ParkingLot.id == lot_id,
            ParkingLot.available == AvailableStatus.ACTIVE,
            Floor.id == floor_id,
            Floor.available == AvailableStatus.ACTIVE
        ).first()
        if not floor:
            return {"message": "Floor not found"}, 404

        spots = ParkingSpot.query.filter_by(
            floor_id=floor.id,
            available=AvailableStatus.ACTIVE
        ).order_by(ParkingSpot.spot_id).all()

        return {
            "spots": [
                {
                    "spot_id": spot.id,
                    "spot_number": spot.spot_id,
                    "status": (
                        "AVAILABLE"
                        if spot.status == BookingStatus.SPOT_AVAILABLE
                        else "BOOKED"
                    )
                }
                for spot in spots
            ]
        }, 200
