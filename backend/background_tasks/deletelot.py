from models import ParkingLot, Floor, ParkingSpot, BookingStatus, AvailableStatus, db
from extensions import celery

@celery.task
def check_and_delete_lot(lot_id: int):

    try:

        lot = ParkingLot.query.filter_by(id=lot_id).with_for_update().first()

        if not lot:
            return

        if lot.available not in [AvailableStatus.PENDING, AvailableStatus.BLOCK]:
            return

        occupied_spot = db.session.query(ParkingSpot).join(
            Floor, ParkingSpot.floor_id == Floor.id
        ).filter(
            Floor.parking_lot_id == lot_id,
            ParkingSpot.available == AvailableStatus.ACTIVE,
            ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
        ).with_for_update().limit(1).first()

        if not occupied_spot:

            lot.available = AvailableStatus.DELETE
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error deleting lot {lot_id}: {e}")

    finally:
        db.session.close()