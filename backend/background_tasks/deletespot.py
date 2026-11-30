from models import ParkingSpot, BookingStatus, AvailableStatus, db
from extensions import celery

@celery.task
def check_and_delete_spot(spot_id: int):

    try:

        spot = ParkingSpot.query.filter_by(id=spot_id).with_for_update().first()

        if not spot:
            return

        if spot.available not in [AvailableStatus.PENDING, AvailableStatus.BLOCK]:
            return

        occupied_spot = db.session.query(ParkingSpot).filter(
            ParkingSpot.id == spot_id,
            ParkingSpot.available == AvailableStatus.ACTIVE,
            ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
        ).with_for_update().limit(1).first()

        if not occupied_spot:

            spot.available = AvailableStatus.DELETE
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error deleting spot {spot_id}: {e}")

    finally:
        db.session.close()