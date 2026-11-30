from models import ParkingSpot, BookingStatus, AvailableStatus, db
from extensions import celery

@celery.task
def check_and_block_spot(spot_id: int):

    try:

        spot = ParkingSpot.query.filter_by(id=spot_id).with_for_update().first()

        if not spot:
            return

        if spot.available != AvailableStatus.PENDING:
            return

        occupied_spot = db.session.query(ParkingSpot).filter(
            ParkingSpot.id == spot_id,
            ParkingSpot.available == AvailableStatus.ACTIVE,
            ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
        ).with_for_update().limit(1).first()

        if not occupied_spot:

            spot.available = AvailableStatus.BLOCK
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error blocking spot {spot_id}: {e}")

    finally:
        db.session.close()